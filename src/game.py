from enum import Enum, auto
from typing import Any

from mazegenerator import MazeGenerator

from .ghost import Ghost, GhostMode
from .maze import Board
from .player import Player


class State(Enum):
    """Overall state of a game session."""

    RUNNING = auto()
    LEVEL_WON = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class Game:
    """Game rules and state: levels, score, lives, timers and collisions.

    This class holds no rendering code; views read its state to draw it.
    """

    MAX_LEVEL: int = 10
    PLAYER_SPEED: float = 7.0
    GHOST_SPEED: float = 5  # level 1: half the player speed
    GHOST_UP: float = 0.23  # per level half the player / max_level + 10%
    TIME_PER_GUM: float = 1  # it's a guess maybe change later
    TIME_DECAY: float = 0.90  # time decrease by 10% in each level

    def __init__(self, config: dict[str, Any]) -> None:
        """Start a new game at level 1.

        Args:
            config: Validated settings returned by ``Parser.parse``.
        """
        self.config: dict[str, Any] = config
        self.score: int = 0
        self.level: int = 1
        self.state: State = State.RUNNING
        self.invicible: bool = False
        self.lives: int = self.config["lives"]
        self.load_level()

    def load_level(self) -> None:
        """Generate the maze for the current level and place every entity.

        Level 1 uses the fixed seed 42; later levels use seed 0, which the
        maze generator treats as random. Ghost speed rises with the level
        and the time limit shrinks with it.
        """
        seed: int = 42 if self.level == 1 else 0
        self.board: Board = Board(
            MazeGenerator(size=self.config["level"], seed=seed)
        )
        self.pacgums: set[tuple[int, int]] = self.board.pacgums()
        self.sup_gums: set[tuple[int, int]] = self.board.supgums_spawn()
        self.player_spawn: tuple[int, int] = self.board.pacman_spawn()
        self.player: Player = Player(
            spawn=self.player_spawn, speed=self.PLAYER_SPEED, board=self.board
        )
        ghost_sp: float = self.GHOST_SPEED + self.GHOST_UP * (self.level - 1)
        self.ghosts: list[Ghost] = [
            Ghost(spawn=corner, speed=ghost_sp, board=self.board, g_id=id)
            for id, corner in enumerate(self.sup_gums)
        ]
        self.time_left: float = (
            len(self.pacgums)
            * self.TIME_PER_GUM
            * self.TIME_DECAY ** (self.level - 1)
        )
        self.power_time: float = 0.0
        self.POWER_DURATION: float = min(30, len(self.pacgums) * 0.04)

    def update(self, dt: float) -> None:
        """Advance the game by one frame.

        Ticks the level and power-up timers, moves the player and ghosts,
        then resolves eating, collisions and level completion. Does
        nothing once the game is no longer running.

        Args:
            dt: Seconds elapsed since the previous frame.
        """
        if self.state is not State.RUNNING:
            return

        self.time_left -= dt
        if self.time_left <= 0:
            self.state = State.GAME_OVER
            return

        if self.power_time > 0:
            self.power_time -= dt
            if self.power_time <= 0:
                self.power_time = 0.0
                for ghost in self.ghosts:
                    if ghost.mode is GhostMode.FRIGHTENED:
                        ghost.set_mode(GhostMode.CHASE)

        self.player.update(dt)
        for ghost in self.ghosts:
            ghost.set_target(self.player)
            ghost.update(dt)

        self._eat_gums()
        self._check_collisions()
        self._check_level_complete()

    def _eat_gums(self) -> None:
        """Eat the gum on the player's tile, if any, and add its points.

        A super-pacgum also starts the power-up timer and frightens every
        ghost that is not already eaten.
        """
        block: tuple[int, int] = (self.player.x, self.player.y)
        if block in self.pacgums:
            self.pacgums.discard(block)
            self.score += self.config["points_per_pacgum"]
        elif block in self.sup_gums:
            self.sup_gums.discard(block)
            self.score += self.config["points_per_super_pacgum"]
            self.power_time = self.POWER_DURATION
            for ghost in self.ghosts:
                if ghost.mode is not GhostMode.EATEN:
                    ghost.set_mode(GhostMode.FRIGHTENED)

    def _check_collisions(self) -> None:
        """Resolve contact between the player and each ghost.

        Contact means both on-screen positions are less than half a tile
        apart on each axis. A frightened ghost is eaten for points; a
        chasing ghost costs a life unless invincibility is on.
        """
        px, py = self.player.visual_position()
        for ghost in self.ghosts:
            if ghost.mode is GhostMode.EATEN:
                continue
            gx, gy = ghost.visual_position()
            if abs(px - gx) >= 0.5 or abs(py - gy) >= 0.5:
                continue
            if ghost.mode is GhostMode.FRIGHTENED:
                self.score += self.config["points_per_ghost"]
                ghost.set_mode(GhostMode.EATEN)
            elif not self.invicible:
                self._lose_life()
                return

    def _lose_life(self) -> None:
        """Remove a life, then end the game or respawn everyone."""
        self.lives -= 1
        if self.lives <= 0:
            self.state = State.GAME_OVER
            return
        self.player.reset()
        for ghost in self.ghosts:
            ghost.reset()
        self.power_time = 0.0

    def _check_level_complete(self) -> None:
        """Go to the next level, or win, once every gum has been eaten."""
        if self.pacgums or self.sup_gums:
            return
        if self.level >= self.MAX_LEVEL:
            self.state = State.VICTORY
        else:
            self.level += 1
            # self.state = State.LEVEL_WON
            self.load_level()

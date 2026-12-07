from src.utils.entity import Direction, Entity

from .maze import Board


class Player(Entity):
    """The player-controlled entity, steered by the last key pressed."""

    def __init__(
        self, spawn: tuple[int, int], speed: float, board: Board
    ) -> None:
        """Create the player, standing still on its spawn tile.

        Args:
            spawn: Grid tile the player starts and respawns on.
            speed: Speed in tiles per second.
            board: Maze the player moves through.
        """
        super().__init__(spawn, speed, board)
        self.dir_wanted: Direction = Direction.NONE  # last key pressed

    def _choose_direction(self) -> None:
        """Turn to the wanted direction if open, else keep going or stop.

        The wanted direction stays buffered, so a turn pressed early is
        taken at the next tile where it becomes possible.
        """
        if self._can_move(self.dir_wanted):
            self.direction: Direction = self.dir_wanted
        elif not self._can_move(self.direction):
            self.direction = Direction.NONE

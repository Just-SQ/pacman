from abc import ABC, abstractmethod
from enum import Enum

from src.maze import Board


class Direction(Enum):
    """Movement direction; each value is its ``(dx, dy)`` grid step.

    ``y`` grows downwards, matching the row order of the board grid.
    """

    NONE = (0, 0)
    UP = (0, -1)
    DOWN = (0, 1)
    RIGHT = (1, 0)
    LEFT = (-1, 0)


class Entity(ABC):
    """Base class for anything that moves tile by tile through the maze.

    The entity sits on tile ``(x, y)`` and ``progress`` (0 to 1) says how
    far it is towards the next tile in ``direction``. Subclasses decide
    where to go by implementing ``_choose_direction``.
    """

    MOVES: tuple[Direction, Direction, Direction, Direction] = (
        Direction.UP,
        Direction.DOWN,
        Direction.LEFT,
        Direction.RIGHT,
    )

    OPPOSITE: dict[Direction, Direction] = {
        Direction.NONE: Direction.NONE,
        Direction.UP: Direction.DOWN,
        Direction.DOWN: Direction.UP,
        Direction.LEFT: Direction.RIGHT,
        Direction.RIGHT: Direction.LEFT,
    }

    def __init__(
        self, spawn: tuple[int, int], speed: float, board: Board
    ) -> None:
        """Place the entity, standing still, on its spawn tile.

        Args:
            spawn: Grid tile the entity starts and respawns on.
            speed: Speed in tiles per second.
            board: Maze the entity moves through.
        """
        self.spawn: tuple[int, int] = spawn
        self.x: int = self.spawn[0]
        self.y: int = self.spawn[1]
        self.speed: float = speed  # speed=1 -> "crosses 1 tiles per second"
        self.direction: Direction = Direction.NONE
        self.progress: float = 0.0
        self.board: Board = board

    @abstractmethod
    def _choose_direction(self) -> None:
        """Set ``direction`` for the next step; called on every new tile."""
        pass

    @property
    def next_tile(self) -> tuple[int, int]:
        """The tile one step ahead in the current direction."""
        dx, dy = self.direction.value
        return (self.x + dx, self.y + dy)

    def reset(self) -> None:
        """Put the entity back on its spawn tile, standing still."""
        self.x, self.y = self.spawn
        self.direction = Direction.NONE
        self.progress = 0.0

    def update(self, dt: float) -> None:
        """Advance along the current direction.

        When the entity reaches the next tile it moves onto it and picks
        a new direction. A stopped entity first tries to pick one.

        Args:
            dt: Seconds elapsed since the previous frame.
        """
        if self.direction == Direction.NONE:
            self._choose_direction()
            if self.direction == Direction.NONE:
                return
        self.progress += self.speed * dt
        if self.progress >= 1.00:
            self.progress -= 1.00
            self.x, self.y = self.next_tile
            self._choose_direction()

    def visual_position(self) -> tuple[float, float]:
        """Return the position between tiles, for drawing and collisions.

        Returns:
            The ``(x, y)`` position in tile units, with fractions.
        """
        dx, dy = self.direction.value
        return (self.x + dx * self.progress, self.y + dy * self.progress)

    def _can_move(self, direction: Direction) -> bool:
        """Tell whether the tile one step in ``direction`` is walkable.

        Args:
            direction: Direction to test.

        Returns:
            True if that tile is a corridor; always False for ``NONE``.
        """
        if direction == Direction.NONE:
            return False
        dx, dy = direction.value
        return self.board.is_walkable((self.x + dx, self.y + dy))

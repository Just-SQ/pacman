from mazegenerator import MazeGenerator


class Board:
    """Tile grid built from the cell maze made by ``MazeGenerator``.

    Each generator cell becomes a corridor tile at ``(2x + 1, 2y + 1)``,
    and the tiles between cells are corridors wherever the generator left
    no wall, so walls get their own tiles.
    """

    WALL: int = 0
    CORRIDOR: int = 1

    def __init__(self, maze_gen: MazeGenerator) -> None:
        """Build the tile grid from a generated maze.

        Args:
            maze_gen: Generator whose ``maze`` holds one wall bitmask
                per cell.
        """
        self.maze: list[list[int]] = maze_gen.maze
        self.height: int = len(self.maze)
        self.width: int = len(self.maze[0])
        self.grid: list[list[int]] = self._create_grid()

    def _create_grid(self) -> list[list[int]]:
        """Turn the cell bitmasks into a ``(2h + 1) x (2w + 1)`` tile grid.

        Cells equal to 15 (walled on all four sides, used by the
        generator's "42" logo) stay solid. Other cells open their own
        tile, plus the tile to the east or south when that wall is absent.

        Returns:
            The grid, indexed ``grid[y][x]``, of ``WALL``/``CORRIDOR``.
        """
        grid: list[list[int]] = [
            [self.WALL for _ in range(2 * self.width + 1)]
            for _ in range(2 * self.height + 1)
        ]
        for y in range(self.height):
            for x in range(self.width):
                cell: int = self.maze[y][x]
                if cell == 15:
                    continue
                grid[2 * y + 1][2 * x + 1] = self.CORRIDOR
                if not cell & 2:  # no east wall
                    grid[2 * y + 1][2 * x + 2] = self.CORRIDOR
                if not cell & 4:  # no south wall
                    grid[2 * y + 2][2 * x + 1] = self.CORRIDOR
        return grid

    def is_walkable(self, square: tuple[int, int]) -> bool:
        """Tell whether a tile is a corridor inside the grid.

        Args:
            square: ``(x, y)`` tile to check.

        Returns:
            True for a corridor tile, False for a wall or out of bounds.
        """
        x, y = square
        if not (0 <= x < len(self.grid[0]) and 0 <= y < len(self.grid)):
            return False
        return self.grid[y][x] == self.CORRIDOR

    def supgums_spawn(self) -> set[tuple[int, int]]:
        """Return the four corner tiles.

        These hold the super-pacgums and are also where ghosts spawn.

        Returns:
            The set of corner tiles.
        """
        return {
            (1, 1),
            (2 * self.width - 1, 2 * self.height - 1),
            (2 * self.width - 1, 1),
            (1, 2 * self.height - 1),
        }

    def pacman_spawn(self) -> tuple[int, int]:
        """Return the player's start tile, in the middle of the maze.

        The generator draws a 7x5-cell "42" logo in the centre; this
        picks the open cell in the middle of that logo.

        Returns:
            The ``(x, y)`` spawn tile.
        """
        logo_w, logo_h = 7, 5
        x: int = (self.width - logo_w) // 2 + 3
        y: int = (self.height - logo_h) // 2 + 2
        return x * 2 + 1, y * 2 + 1

    def pacgums(self) -> set[tuple[int, int]]:
        """Return every corridor tile that starts with a normal pacgum.

        Corners (super-pacgums) and the player's spawn tile are left out.

        Returns:
            The set of pacgum tiles.
        """
        pacgums: set[tuple[int, int]] = set()
        for y in range(len(self.grid)):
            for x in range(len(self.grid[0])):
                if self.is_walkable((x, y)):
                    pacgums.add((x, y))
        pacgums -= self.supgums_spawn()
        pacgums.discard(self.pacman_spawn())
        return pacgums

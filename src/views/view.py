import pyglet

from src import constants, types


class View:
    """Base class for one screen of the game (menu, game, results...).

    ``update`` and ``key_handler`` return the view to switch to, or None
    to stay on this one. The defaults do nothing.
    """

    def draw(self) -> None:
        """Draw this screen."""

    def update(self, dt: float) -> View | None:
        """Advance this screen by one frame.

        Args:
            dt: Seconds elapsed since the previous frame.

        Returns:
            The view to switch to, or None to stay.
        """

    def key_handler(self, symbol: int) -> View | None:
        """Handle a key press.

        Args:
            symbol: pyglet key code of the pressed key.

        Returns:
            The view to switch to, or None to stay.
        """
        return None

    @staticmethod
    def image(name: str) -> pyglet.image.AbstractImage:
        """Load ``assets/images/<name>.png``.

        Args:
            name: Image file name without folder or extension.

        Returns:
            The loaded image.
        """
        return pyglet.image.load(f"assets/images/{name}.png")

    @staticmethod
    def text(
        string: str,
        x: int,
        y: int,
        size: int = 28,
        color: types.Color = constants.WHITE,
    ) -> pyglet.text.Label:
        """Create a text label.

        Args:
            string: Text to show.
            x: Left edge in window pixels.
            y: Baseline in window pixels, measured from the bottom.
            size: Font size in points.
            color: RGBA text colour.

        Returns:
            The label, ready to draw.
        """
        return pyglet.text.Label(string, x=x, y=y, font_size=size, color=color)

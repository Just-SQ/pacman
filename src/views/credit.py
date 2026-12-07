import pyglet
from pyglet.window import key

from src import constants
from src.views.view import View


class CreditView(View):
    """Credits screen listing the project's authors."""

    def __init__(self, menu_view: View) -> None:
        """Build the credits screen.

        Args:
            menu_view: View to go back to when Esc is pressed.
        """
        self.menu_view: View = menu_view
        self.background: pyglet.image.AbstractImage = self.image("menu_bg")
        self.title: pyglet.image.AbstractImage = self.image("title_credit")
        self.lines: list[pyglet.text.Label] = [
            self.text("A 42 project", 613, 540, 30),
            self.text("Made by rkadri and asaqi", 489, 480, 30),
            self.text("Esc to go back", 650, 80, 20, color=constants.GREY),
        ]

    def draw(self) -> None:
        """Draw the background, title and credit lines."""
        self.background.blit(0, 0)
        self.title.blit(0, 800)
        for line in self.lines:
            line.draw()

    def key_handler(self, symbol: int) -> View | None:
        """Go back to the menu on Esc.

        Args:
            symbol: pyglet key code of the pressed key.

        Returns:
            The menu view on Esc, otherwise None.
        """
        if symbol == key.ESCAPE:
            return self.menu_view
        return None

from typing import Any

import pyglet

from src import constants

from .views import View
from .views.menu import MenuView


class GameWindow(pyglet.window.Window):
    """Main window that forwards frames and key presses to the current view.

    Whenever a view returns another view, the window switches to it.
    """

    def __init__(self, settings: dict[str, Any]) -> None:
        """Open the window, schedule the frame clock and show the menu.

        Args:
            settings: Validated settings returned by ``Parser.parse``.
        """
        super().__init__(
            constants.WINDOW_WIDTH, constants.WINDOW_HEIGHT, caption="Pac-Man"
        )
        pyglet.clock.schedule_interval(self.update, 1 / constants.FPS)

        self.current_view: View = MenuView(settings)
        self.settings: dict[str, Any] = settings

    def update(self, dt: float) -> None:
        """Update the current view and switch to the view it returns.

        Args:
            dt: Seconds elapsed since the previous frame.
        """
        next_view = self.current_view.update(dt)
        if next_view is not None:
            self.current_view = next_view

    def on_draw(self) -> None:
        """Clear the window and draw the current view (pyglet event)."""
        self.clear()
        self.current_view.draw()

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Send a key press to the current view (pyglet event).

        Args:
            symbol: pyglet key code of the pressed key.
            modifiers: Bitmask of held modifier keys (unused).
        """
        next_view = self.current_view.key_handler(symbol)
        if next_view is not None:
            self.current_view = next_view

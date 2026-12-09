import json

import pyglet
from pyglet.window import key

from src import constants
from src.views import View


class ResultsView(View):
    """Win or game-over screen that asks for a name to save the score."""

    def __init__(
        self,
        menu_view: View,
        highscore_filename: str,
        victory: bool,
        score: int,
    ) -> None:
        """Build the results screen with an empty name field.

        Args:
            menu_view: View to return to once the score is saved.
            highscore_filename: JSON file the score is saved to.
            victory: True to show the win title, False for game over.
            score: Final score of the game.
        """
        self.menu_view: View = menu_view
        self.highscore_filename: str = highscore_filename
        self.score: int = score
        self.name: str = ""

        self.background: pyglet.image.AbstractImage = self.image("menu_bg")
        self.title: pyglet.image.AbstractImage = self.image(
            "title_you_win" if victory else "title_game_over"
        )
        self.score_label: pyglet.text.Label = self.text(
            f"SCORE {score}", 624, 640, 24, constants.YELLOW
        )
        self.prompt: pyglet.text.Label = self.text(
            "ENTER YOUR NAME", 615, 520, 18, constants.GREY
        )
        self.name_label: pyglet.text.Label = self.text(
            f"{self.name:_<10}", 614, 440, 36
        )
        self.hint: pyglet.text.Label = self.text(
            "press enter to save", 637, 90, 14, constants.GREY
        )

    def dump_score(self) -> None:
        """Add the score to the highscore file under the entered name.

        If the name is already in the file, only its best score is kept.
        Invalid entries are dropped. A file that cannot be read is treated
        as empty and rewritten; a failed write prints a warning.
        """
        scores: list[dict[str, int]] = []
        try:
            with open(self.highscore_filename, "r") as f:
                scores = json.load(f)
        except OSError, UnicodeDecodeError:
            pass
        except json.JSONDecodeError:
            print(
                f"[Warning]: {self.highscore_filename} is"
                + "not a valid json, ignored"
            )
        if not isinstance(scores, list):
            print(
                f"[Warning]: {self.highscore_filename} must be a list, ignored"
            )
            scores = []

        valid_scores: list[dict[str, int]] = []
        score_updated: bool = False
        for score in scores:
            if isinstance(score, dict) and len(score) == 1:
                name, val = next(iter(score.items()))
                if type(val) is int and val >= 0:
                    if name == self.name.strip():
                        score_updated = True
                        val = max(val, self.score)
                    valid_scores.append({name: val})
        if not score_updated:
            valid_scores.append({self.name.strip(): self.score})

        try:
            with open(self.highscore_filename, "w") as f:
                json.dump(valid_scores, f, indent=4)
        except OSError, UnicodeDecodeError:
            print(f"[Warning]: could not save {self.highscore_filename}")

    def draw(self) -> None:
        """Draw the title, final score and name prompt."""
        self.background.blit(0, 0)
        self.title.blit(0, 720)
        self.score_label.draw()
        self.prompt.draw()
        self.name_label.draw()
        self.hint.draw()

    def key_handler(self, symbol: int) -> View | None:
        """Edit the name, or save the score and leave on Enter.

        Letters, digits and spaces are added up to 10 characters, and
        Backspace deletes one. Enter only works once the name has at
        least one non-space character.

        Args:
            symbol: pyglet key code of the pressed key.

        Returns:
            The menu view once the score is saved, otherwise None.
        """
        if symbol == key.RETURN and self.name.strip():
            self.dump_score()
            return self.menu_view
        if len(self.name) < 10 and (
            (key.A <= symbol <= key.Z)
            or (key._0 <= symbol <= key._9)
            or symbol == key.SPACE
        ):
            self.name += chr(symbol).upper()
        if symbol == key.BACKSPACE:
            self.name = self.name[:-1]
        self.name_label.text = f"{self.name:_<10}"
        return None

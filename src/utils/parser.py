import json
from typing import Any


class Parser:
    """Load the JSON config file and replace invalid values with defaults.

    Lines starting with ``#`` are comments. Missing, invalid or
    out-of-range values are replaced by ``DEFAULT_CONFIG`` with a warning,
    and unknown keys are reported and left unused.
    """

    DEFAULT_CONFIG: dict[str, Any] = {
        "highscore_filename": "leaderboard.json",
        "level": (10, 10),
        "lives": 3,
        "points_per_pacgum": 10,
        "points_per_super_pacgum": 50,
        "points_per_ghost": 200,
    }
    BOUNDS: dict[str, tuple[int, int]] = {
        "lives": (1, 99),
        "points_per_pacgum": (1, 100000),
        "points_per_super_pacgum": (1, 100000),
        "points_per_ghost": (1, 100000),
        "level": (5, 25),
    }

    def __init__(self, path: str) -> None:
        """Store the config path; nothing is read yet.

        Args:
            path: Path to the JSON config file.
        """
        self.path: str = path

    def parse(self) -> dict[str, Any]:
        """Read, decode and validate the config file.

        Comment lines are replaced by blank lines, so JSON error line
        numbers still match the file.

        Returns:
            Settings with every key of ``DEFAULT_CONFIG`` present and valid.

        Raises:
            OSError: If the file cannot be opened or read.
            json.JSONDecodeError: If the content is not valid JSON.
            ValueError: If the top-level JSON value is not an object.
        """
        string: str = ""
        with open(self.path) as f:
            for line in f:
                if not line.strip().startswith("#"):
                    string += line
                else:
                    string += "\n"
        loaded_str: Any = json.loads(string)
        return self._validate(loaded_str)

    def _validate(self, loaded_str: Any) -> dict[str, Any]:
        """Check every expected key, filling in defaults where needed.

        Args:
            loaded_str: The decoded JSON value.

        Returns:
            The same dictionary, fixed in place.

        Raises:
            ValueError: If ``loaded_str`` is not a dictionary.
        """
        result: Any = loaded_str
        if not isinstance(result, dict):
            raise ValueError("top level must be a JSON object")
        unknown: set[Any] = set(result) - set(self.DEFAULT_CONFIG)
        for key in unknown:
            print(f"Warning: unknown key '{key}' ignored")
        for key in self.DEFAULT_CONFIG:
            if key not in result:
                result[key] = self.DEFAULT_CONFIG[key]
                print(f"Warning: '{key}' is missing, using {result[key]}")
            elif key == "level":
                self._validate_level(result, key)
            elif key in self.BOUNDS:
                self._validate_int_keys(result, key)
            elif key == "highscore_filename":
                self._validate_filename(result, key)
        return result

    def _validate_int_keys(self, result: dict[str, Any], key: str) -> None:
        """Make ``result[key]`` an int within ``BOUNDS``, else the default.

        Booleans are rejected even though Python treats them as ints.

        Args:
            result: Config dictionary, changed in place.
            key: Name of the integer setting to check.
        """
        low, high = self.BOUNDS[key]
        try:
            if isinstance(result[key], bool):
                raise ValueError()
            result[key] = int(result[key])
            if result[key] < low or result[key] > high:
                raise ValueError()
        except Exception:
            result[key] = self.DEFAULT_CONFIG[key]
            print(
                f"Warning: {key} must be an integer "
                f"between {low} and {high}, using {result[key]}"
            )

    def _validate_level(self, result: dict[str, Any], key: str) -> None:
        """Make ``result[key]`` a ``(width, height)`` tuple within bounds.

        Anything else is replaced by the default size.

        Args:
            result: Config dictionary, changed in place.
            key: Name of the maze size setting.
        """
        low, high = self.BOUNDS[key]
        try:
            if len(result[key]) != 2:
                raise ValueError()
            result[key][0] = int(result[key][0])
            result[key][1] = int(result[key][1])
            if not self._level_inbound(result, key, low, high):
                raise ValueError()
            result[key] = tuple(result[key])
        except Exception:
            result[key] = self.DEFAULT_CONFIG[key]
            print(
                f"Warning: {key} must be [width, height] "
                f"each one between {low} and {high}, using {result[key]}"
            )

    def _level_inbound(
        self, result: dict[str, Any], key: str, low: int, high: int
    ) -> Any:
        """Tell whether both maze dimensions lie within ``[low, high]``.

        Args:
            result: Config dictionary holding the size.
            key: Name of the maze size setting.
            low: Smallest allowed dimension.
            high: Largest allowed dimension.

        Returns:
            True if width and height are both in range.
        """
        return low <= result[key][0] <= high and low <= result[key][1] <= high

    def _validate_filename(self, result: dict[str, Any], key: str) -> None:
        """Make ``result[key]`` a ``.json`` filename, else the default.

        Args:
            result: Config dictionary, changed in place.
            key: Name of the highscore filename setting.
        """
        try:
            if not result[key].endswith(".json") or "\0" in result[key]:
                raise ValueError()
        except Exception:
            result[key] = self.DEFAULT_CONFIG[key]
            print(
                f"Warning: '{key}' Invalid input. it must be a valid "
                "JSON filename ('.json' in the end),"
                "using 'leaderboard.json'"
            )

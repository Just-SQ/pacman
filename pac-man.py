import os
import sys
from json import JSONDecodeError

import pyglet

from src import GameWindow
from src.utils import Parser


def main() -> None:
    """Parse the command line, load the config and start the game window.

    When running as a frozen (PyInstaller) build with no argument, the
    bundled ``config.json`` is used. The working directory is then moved
    to the program's directory so asset paths resolve.
    """
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        sys.argv.append(
            os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "config.json"
            )
        )

    if len(sys.argv) != 2:
        raise ValueError(f"usage: {sys.argv[0]} config_file")

    config_file: str = sys.argv[1]

    parser: Parser = Parser(os.path.abspath(config_file))

    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    _ = GameWindow(parser.parse())
    pyglet.app.run()


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        print(f"Could not read Config file: {e}")
    except JSONDecodeError as e:
        print(f"Invalid Json: {e.msg}")
        print(f"Line: {e.lineno}")
    except KeyboardInterrupt, EOFError:
        pass
    except Exception as e:
        print(f"[ERROR]: {e}")
        sys.exit(1)

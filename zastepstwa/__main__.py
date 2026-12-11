"""Uruchamianie:
    python -m zastepstwa          -> aplikacja okienkowa
    python -m zastepstwa --once   -> jedno sprawdzenie bez okna (np. z crona)
"""

from __future__ import annotations

import argparse
import logging
import sys

from .i18n import set_language, t


def _load_language() -> None:
    """Język z ustawień (domyślnie angielski) także dla wiersza poleceń."""
    from .storage import load_config

    try:
        set_language(load_config().language)
    except Exception:  # uszkodzony plik ustawień: zostajemy przy angielskim
        pass


def main() -> None:
    _load_language()
    parser = argparse.ArgumentParser(prog="zastepstwa", description=t("cli_description"))
    parser.add_argument("--once", action="store_true", help=t("cli_once"))
    args = parser.parse_args()

    if args.once:
        from .checker import check
        from .storage import load_config

        logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
        config = load_config()
        if not config.is_complete():
            sys.exit(t("cli_incomplete"))
        check(config)
        return

    from .app import run

    run()


if __name__ == "__main__":
    main()

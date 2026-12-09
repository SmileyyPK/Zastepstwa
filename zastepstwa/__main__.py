"""Uruchamianie:
    python -m zastepstwa          -> aplikacja okienkowa
    python -m zastepstwa --once   -> jedno sprawdzenie bez okna (np. z crona)
"""

from __future__ import annotations

import argparse
import logging
import sys


def main() -> None:
    parser = argparse.ArgumentParser(prog="zastepstwa", description="Zastępstwa z Librusa na Discorda.")
    parser.add_argument("--once", action="store_true", help="sprawdź raz bez okna i zakończ")
    args = parser.parse_args()

    if args.once:
        from .checker import check
        from .storage import load_config

        logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
        config = load_config()
        if not config.is_complete():
            sys.exit("Najpierw uzupełnij ustawienia w aplikacji (python -m zastepstwa).")
        check(config)
        return

    from .app import run

    run()


if __name__ == "__main__":
    main()

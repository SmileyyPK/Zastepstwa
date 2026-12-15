"""Uruchamianie:
    python -m classping          -> aplikacja okienkowa
    python -m classping --once   -> jedno sprawdzenie bez okna (np. z crona)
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


def _save_language(code: str) -> None:
    """SmileyyHub --language: zapisujemy jak wybór w oknie."""
    from .storage import load_config, save_config

    try:
        config = load_config()
    except Exception:  # uszkodzony plik ustawień: nie nadpisujemy go
        return
    if config.language != code:
        config.language = code
        save_config(config)


def main(argv: list[str] | None = None) -> None:
    from .hub import parse
    from .storage import migrate_legacy

    migrate_legacy()  # ustawienia ze starej nazwy (~/.zastepstwa) przechodzą do ~/.classping
    hub = parse(sys.argv[1:] if argv is None else argv)  # SmileyyHub: --settings, --language en|pl
    if hub.language:
        _save_language(hub.language)
    _load_language()
    parser = argparse.ArgumentParser(prog="classping", description=t("cli_description"))
    parser.add_argument("--once", action="store_true", help=t("cli_once"))
    args = parser.parse_args(hub.rest)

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

    run(open_settings=hub.settings)


if __name__ == "__main__":
    main()

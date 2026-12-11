"""Jedno sprawdzenie: Librus -> nowe zmiany -> Discord."""

from __future__ import annotations

import logging
from datetime import date, timedelta

from .discord import send_changes
from .i18n import t
from .librus import LibrusClient
from .parser import Change, parse_changes
from .storage import Config, load_seen, save_seen

log = logging.getLogger("zastepstwa")


def upcoming_mondays(weeks: int, today: date | None = None) -> list[date]:
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    return [monday + timedelta(weeks=i) for i in range(weeks)]


def fetch_changes(config: Config) -> list[Change]:
    """Loguje się i zbiera zmiany z bieżącego i kolejnych tygodni (od dziś)."""
    client = LibrusClient(config.login, config.password)
    client.sign_in()
    today = date.today().isoformat()
    changes: list[Change] = []
    for monday in upcoming_mondays(config.weeks_ahead):
        changes += [c for c in parse_changes(client.timetable_html(monday)) if c.date >= today]
    return changes


def check(config: Config) -> tuple[list[Change], list[Change]]:
    """Wysyła na Discorda tylko zmiany, o których jeszcze nie było powiadomienia.

    Zwraca (nowe, wszystkie nadchodzące).
    """
    seen = load_seen()
    changes = fetch_changes(config)
    new = [c for c in changes if c.key not in seen]
    if new:
        send_changes(config.webhook_url, new)
        # Zapisujemy dopiero po udanej wysyłce — przy błędzie spróbujemy ponownie.
        save_seen(seen | {c.key for c in new})
        log.info(t("cli_sent", count=len(new)))
    else:
        log.info(t("cli_nothing_new"))
    return new, changes

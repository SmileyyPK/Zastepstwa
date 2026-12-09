"""Wysyłanie powiadomień przez webhook Discorda."""

from __future__ import annotations

from datetime import date

import requests

from .parser import Change

WEEKDAYS = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]
COLORS = {"zastępstwo": 0xF5A623, "odwołane": 0xE74C3C}
DEFAULT_COLOR = 0x5865F2
EMBEDS_PER_MESSAGE = 10  # limit Discorda


class DiscordError(Exception):
    """Webhook odrzucił wiadomość."""


def _day_label(iso_date: str) -> str:
    try:
        day = date.fromisoformat(iso_date)
    except ValueError:
        return iso_date
    return f"{WEEKDAYS[day.weekday()]}, {day:%d.%m}"


def build_embed(change: Change) -> dict:
    hours = f" ({change.time_from}–{change.time_to})" if change.time_from else ""
    fields = [
        {"name": "Przedmiot", "value": change.subject or "—", "inline": True},
        {"name": "Nauczyciel / sala", "value": change.teacher or "—", "inline": True},
    ]
    fields += [{"name": key, "value": value, "inline": True} for key, value in change.details]
    return {
        "title": f"{change.kind.capitalize()} — lekcja {change.lesson_no}{hours}",
        "description": f"📅 {_day_label(change.date)}",
        "color": COLORS.get(change.kind, DEFAULT_COLOR),
        "fields": fields[:25],
    }


def _post(webhook_url: str, payload: dict) -> None:
    response = requests.post(webhook_url, json=payload, timeout=20)
    if response.status_code >= 400:
        raise DiscordError(f"Discord odpowiedział {response.status_code}: {response.text[:200]}")


def send_changes(webhook_url: str, changes: list[Change]) -> None:
    """Wysyła zmiany w paczkach po 10 kart (embedów)."""
    for start in range(0, len(changes), EMBEDS_PER_MESSAGE):
        chunk = changes[start : start + EMBEDS_PER_MESSAGE]
        payload = {"username": "Zastępstwa", "embeds": [build_embed(c) for c in chunk]}
        if start == 0:
            payload["content"] = f"🔔 Nowe zmiany w planie lekcji: **{len(changes)}**"
        _post(webhook_url, payload)


def send_test(webhook_url: str) -> None:
    _post(webhook_url, {"username": "Zastępstwa", "content": "✅ Webhook działa — tu będą przychodzić zastępstwa."})

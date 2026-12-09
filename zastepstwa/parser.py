"""Wyciąganie zmian (zastępstwa, odwołane lekcje) z HTML planu lekcji (BeautifulSoup)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Tag

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{1,2}:\d{2}$")


class ParseError(Exception):
    """Strona nie wygląda jak plan lekcji (np. wygasła sesja)."""


@dataclass(frozen=True)
class Change:
    date: str  # 2026-12-09
    lesson_no: int
    time_from: str
    time_to: str
    kind: str  # np. "zastępstwo", "odwołane"
    subject: str
    teacher: str  # nauczyciel i sala, tak jak w Librusie
    details: tuple = field(default_factory=tuple)  # pary (klucz, wartość) z dymka

    @property
    def key(self) -> str:
        """Unikalny identyfikator — po nim rozpoznajemy, czy już o tym powiadamialiśmy."""
        return "|".join([self.date, str(self.lesson_no), self.kind, self.subject, self.teacher])


def _clean(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


def _parse_tooltip(title: str) -> tuple:
    """'<b>Nauczyciel:</b> Jan Kowalski<br>Sala: 12' -> (('Nauczyciel', 'Jan Kowalski'), ('Sala', '12'))"""
    text = BeautifulSoup(title.replace("<br>", "\n").replace("<br/>", "\n"), "html.parser").get_text()
    pairs = []
    for line in text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            if _clean(value):
                pairs.append((_clean(key), _clean(value)))
    return tuple(pairs)


def _parse_cell(cell: Tag, lesson_no: int) -> Change | None:
    label = cell.select_one("div.plan-lekcji-info")
    if label is None:
        return None

    values = [v for k, v in cell.attrs.items() if k.startswith("data") and isinstance(v, str)]
    day = next((v for v in values if DATE_RE.match(v)), "")
    times = [v for v in values if TIME_RE.match(v)] + ["", ""]

    subjects, teachers = [], []
    for block in cell.select("div.text"):
        bold = block.select_one("b")
        if bold is not None:
            subjects.append(_clean(bold.get_text()))
        parts = _clean(block.get_text()).split("-", 1)
        if len(parts) == 2:
            teachers.append(parts[1].strip())

    link = cell.select_one("a[title]")
    details = _parse_tooltip(link["title"]) if link is not None else ()

    return Change(
        date=day,
        lesson_no=lesson_no,
        time_from=times[0],
        time_to=times[1],
        kind=_clean(label.get_text()).lower(),
        subject=" / ".join(subjects),
        teacher=" / ".join(teachers),
        details=details,
    )


def parse_changes(html: str) -> list[Change]:
    """Zwraca wszystkie lekcje z planu, które mają adnotację (zastępstwo, odwołane...)."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one("table.plan-lekcji")
    if table is None:
        raise ParseError("Nie znaleziono planu lekcji — sesja mogła wygasnąć.")

    changes = []
    for row in table.select("tr.line1"):
        number = row.select_one("td.center")
        if number is None or not _clean(number.get_text()).isdigit():
            continue
        lesson_no = int(_clean(number.get_text()))
        for cell in row.select("td#timetableEntryBox"):
            change = _parse_cell(cell, lesson_no)
            if change is not None:
                changes.append(change)
    return sorted(changes, key=lambda c: (c.date, c.lesson_no))

"""Ustawienia i lista już wysłanych powiadomień w ~/.zastepstwa/.

Hasło do Librusa NIE trafia do pliku — trzymamy je w pęku kluczy systemu
(Pęk kluczy na macOS, Menedżer poświadczeń na Windows) przez bibliotekę keyring.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import keyring

from .i18n import normalize

APP_DIR = Path.home() / ".zastepstwa"
CONFIG_FILE = APP_DIR / "config.json"
SEEN_FILE = APP_DIR / "seen.json"
KEYRING_SERVICE = "zastepstwa-librus"


@dataclass
class Config:
    login: str = ""
    webhook_url: str = ""
    interval_minutes: int = 60
    weeks_ahead: int = 2
    language: str = "en"  # język interfejsu: "en" (domyślnie) albo "pl"

    @property
    def password(self) -> str:
        if not self.login:
            return ""
        return keyring.get_password(KEYRING_SERVICE, self.login) or ""

    def is_complete(self) -> bool:
        return bool(self.login and self.webhook_url and self.password)


def _write_private(path: Path, data: object) -> None:
    APP_DIR.mkdir(mode=0o700, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.chmod(path, 0o600)  # tylko właściciel może czytać (jest tu webhook)


def load_config() -> Config:
    if not CONFIG_FILE.exists():
        return Config()
    data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    known = {k: v for k, v in data.items() if k in Config.__dataclass_fields__}
    config = Config(**known)
    config.language = normalize(config.language)  # brak klucza albo nieznany język -> angielski
    return config


def save_config(config: Config, password: str | None = None) -> None:
    _write_private(CONFIG_FILE, asdict(config))
    if password:
        keyring.set_password(KEYRING_SERVICE, config.login, password)


def load_seen() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    return set(json.loads(SEEN_FILE.read_text(encoding="utf-8")))


def save_seen(keys: set[str]) -> None:
    """Zapisuje klucze, pomijając te z minionych dni (klucz zaczyna się od daty)."""
    today = date.today().isoformat()
    _write_private(SEEN_FILE, sorted(k for k in keys if k[:10] >= today))

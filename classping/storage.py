"""Ustawienia i lista już wysłanych powiadomień w ~/.classping/.

Hasło do Librusa NIE trafia do pliku — trzymamy je w pęku kluczy systemu.

- Windows (i inne): Menedżer poświadczeń przez bibliotekę keyring.
- macOS: przez systemowe narzędzie /usr/bin/security. Wpis ufa tylko temu narzędziu, więc każda nowa
  wersja aplikacji czyta hasło bez pytania o hasło do pęku kluczy „login” (wpis z keyring był
  przypisany do podpisu konkretnej wersji i po każdej aktualizacji macOS pytał od nowa).
  Stary wpis z keyring jest przenoszony raz, przy pierwszym odczycie.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import keyring
import keyring.errors

from .i18n import normalize

APP_DIR = Path.home() / ".classping"
CONFIG_FILE = APP_DIR / "config.json"
SEEN_FILE = APP_DIR / "seen.json"
# Nazwy wpisów w pęku kluczy zostają z czasów nazwy Zastępstwa: tam leży już zapisane hasło do Librusa.
KEYRING_SERVICE = "zastepstwa-librus"
MAC_SERVICE = "zastepstwa-librus-mac"  # wpis zapisywany przez /usr/bin/security
LEGACY_DIR = Path.home() / ".zastepstwa"  # dawna nazwa (Zastępstwa, do wersji 1.6)


def migrate_legacy(old: Path | None = None, new: Path | None = None) -> bool:
    """Przenosi ustawienia i listę wysłanych powiadomień ze starego folderu, jeśli nowego jeszcze nie ma."""
    old, new = old or LEGACY_DIR, new or APP_DIR
    if new.exists() or not old.is_dir():
        return False
    try:
        old.rename(new)
    except OSError:
        try:
            shutil.copytree(old, new)
        except OSError:
            return False
    return True
SECURITY = "/usr/bin/security"


def _use_security_tool() -> bool:
    return sys.platform == "darwin" and Path(SECURITY).exists()


def _quote(value: str) -> str:
    """Cudzysłów dla trybu `security -i` (czyta polecenia ze stdin, więc hasła nie widać na liście procesów)."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def parse_security_password(output: str) -> str | None:
    """Wyciąga hasło z wyniku `security find-generic-password -g` (linia `password: ...` na stderr)."""
    for line in output.splitlines():
        if not line.startswith("password:"):
            continue
        value = line[len("password:"):].strip()
        if value.startswith("0x"):  # znaki spoza ASCII albo cudzysłowy: hasło szesnastkowo
            return bytes.fromhex(value[2:].split()[0]).decode("utf-8")
        if len(value) >= 2 and value[0] == value[-1] == '"':
            return value[1:-1]
        return ""
    return None


def _mac_get_password(login: str) -> str | None:
    result = subprocess.run(
        [SECURITY, "find-generic-password", "-s", MAC_SERVICE, "-a", login, "-g"],
        capture_output=True, text=True, timeout=15,
    )
    return parse_security_password(result.stderr) if result.returncode == 0 else None


def _mac_set_password(login: str, password: str) -> None:
    if "\n" in password or "\n" in login:
        raise ValueError("newline")
    # nadpisanie (-U) wymaga zgody w okienku, więc najpierw usuwamy stary wpis
    subprocess.run([SECURITY, "delete-generic-password", "-s", MAC_SERVICE, "-a", login],
                   capture_output=True, timeout=15)
    command = (f"add-generic-password -T {SECURITY} -s {_quote(MAC_SERVICE)} "
               f"-a {_quote(login)} -w {_quote(password)}\n")
    result = subprocess.run([SECURITY, "-i"], input=command, capture_output=True, text=True, timeout=15)
    if result.returncode != 0 or "returned" in result.stderr:
        raise OSError(result.stderr.strip())


def get_password(login: str) -> str:
    if not login:
        return ""
    if _use_security_tool():
        password = _mac_get_password(login)
        if password is not None:
            return password
        try:  # jednorazowo przenosimy hasło zapisane przez starsze wersje
            password = keyring.get_password(KEYRING_SERVICE, login) or ""
        except keyring.errors.KeyringError:
            return ""
        if password:
            try:
                _mac_set_password(login, password)
            except (OSError, ValueError, subprocess.SubprocessError):
                pass
        return password
    return keyring.get_password(KEYRING_SERVICE, login) or ""


def set_password(login: str, password: str) -> None:
    if _use_security_tool():
        try:
            _mac_set_password(login, password)
            return
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    keyring.set_password(KEYRING_SERVICE, login, password)


@dataclass
class Config:
    login: str = ""
    webhook_url: str = ""
    interval_minutes: int = 60
    weeks_ahead: int = 2
    language: str = "en"  # język interfejsu: "en" (domyślnie) albo "pl"

    @property
    def password(self) -> str:
        return get_password(self.login)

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
        set_password(config.login, password)


def load_seen() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    return set(json.loads(SEEN_FILE.read_text(encoding="utf-8")))


def save_seen(keys: set[str]) -> None:
    """Zapisuje klucze, pomijając te z minionych dni (klucz zaczyna się od daty)."""
    today = date.today().isoformat()
    _write_private(SEEN_FILE, sorted(k for k in keys if k[:10] >= today))

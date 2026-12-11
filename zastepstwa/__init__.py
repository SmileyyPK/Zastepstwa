"""Powiadomienia o zastępstwach z Librusa na Discorda."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.5.2"

REPO = "Zastepstwa"  # github.com/SmileyyPK/<REPO>: stąd sprawdzanie aktualizacji
APP_NAME = "Zastepstwa"  # nazwa plików w Releases

"""Logowanie do Librusa Synergia i pobieranie planu lekcji (requests)."""

from __future__ import annotations

from datetime import date, timedelta

import requests

API_URL = "https://api.librus.pl"
SYNERGIA_URL = "https://synergia.librus.pl"
LOGIN_PAGE = f"{SYNERGIA_URL}/loguj/portalRodzina"
AUTH_URL = f"{API_URL}/OAuth/Authorization?client_id=46"
AUTH_2FA_URL = f"{API_URL}/OAuth/Authorization/2FA?client_id=46"
TIMETABLE_URL = f"{SYNERGIA_URL}/przegladaj_plan_lekcji"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}


class LibrusError(Exception):
    """Błąd logowania albo niedostępny Librus."""


class LibrusClient:
    def __init__(self, login: str, password: str, timeout: float = 20) -> None:
        self.login = login
        self.password = password
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def sign_in(self) -> None:
        """Przechodzi ten sam formularz logowania co przeglądarka."""
        s = self.session
        if s.get(API_URL, timeout=self.timeout).status_code == 503:
            raise LibrusError("Librus ma przerwę techniczną. Spróbuję później.")

        s.get(LOGIN_PAGE, params={"v": "1"}, timeout=self.timeout)
        response = s.post(
            AUTH_URL,
            data={"action": "login", "login": self.login, "pass": self.password},
            timeout=self.timeout,
        )
        try:
            payload = response.json()
        except ValueError:
            raise LibrusError("Nieoczekiwana odpowiedź Librusa przy logowaniu.") from None
        if payload.get("status") == "error":
            errors = payload.get("errors") or [{}]
            raise LibrusError(errors[0].get("message", "Błędny login lub hasło."))

        s.get(AUTH_2FA_URL, timeout=self.timeout)
        if "DZIENNIKSID" not in s.cookies:
            raise LibrusError("Logowanie nie powiodło się (brak ciasteczka sesji).")

    def timetable_html(self, monday: date) -> str:
        """Zwraca surowy HTML planu lekcji dla tygodnia zaczynającego się w poniedziałek."""
        if monday.weekday() != 0:
            raise ValueError("Tydzień musi zaczynać się w poniedziałek.")
        week = f"{monday:%Y-%m-%d}_{monday + timedelta(days=6):%Y-%m-%d}"
        response = self.session.post(TIMETABLE_URL, data={"tydzien": week}, timeout=self.timeout)
        response.raise_for_status()
        return response.text

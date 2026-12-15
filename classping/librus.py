"""Logowanie do Librusa Synergia i pobieranie planu lekcji (requests).

Dwa sposoby logowania:
- login z Synergii (np. 1234567u) — ten sam formularz co na synergia.librus.pl;
- e-mail Konta LIBRUS — logowanie na portal.librus.pl (OAuth), pobranie tokenu
  pierwszego podpiętego konta Synergii i zamiana go na sesję w przeglądarkowej Synergii.
"""

from __future__ import annotations

import html
import re
from datetime import date, timedelta
from urllib.parse import parse_qs, urljoin, urlparse

import requests

from .i18n import t

API_URL = "https://api.librus.pl"
SYNERGIA_URL = "https://synergia.librus.pl"
LOGIN_PAGE = f"{SYNERGIA_URL}/loguj/portalRodzina"
AUTH_URL = f"{API_URL}/OAuth/Authorization?client_id=46"
AUTH_2FA_URL = f"{API_URL}/OAuth/Authorization/2FA?client_id=46"
TIMETABLE_URL = f"{SYNERGIA_URL}/przegladaj_plan_lekcji"

PORTAL_URL = "https://portal.librus.pl"
PORTAL_CLIENT_ID = "VaItV6oRutdo8fnjJwysnTjVlvaswf52ZqmXsJGP"
PORTAL_REDIRECT = "app://librus"
PORTAL_AUTHORIZE_URL = (
    f"{PORTAL_URL}/oauth2/authorize?client_id={PORTAL_CLIENT_ID}"
    f"&redirect_uri={PORTAL_REDIRECT}&response_type=code"
)
PORTAL_LOGIN_URL = f"{PORTAL_URL}/konto-librus/login/action"
PORTAL_TOKEN_URL = f"{PORTAL_URL}/oauth2/access_token"
PORTAL_ACCOUNTS_URL = f"{PORTAL_URL}/api/v3/SynergiaAccounts"
AUTO_LOGIN_URL = f"{API_URL}/3.0/AutoLoginToken"
TOKEN_LOGIN_URL = f"{SYNERGIA_URL}/loguj/token/{{token}}/przenies"
MAX_REDIRECTS = 10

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

    @property
    def uses_email(self) -> bool:
        return "@" in self.login

    def sign_in(self) -> None:
        """Loguje się loginem Synergii albo e-mailem Konta LIBRUS (gdy login zawiera „@”)."""
        if self.session.get(API_URL, timeout=self.timeout).status_code == 503:
            raise LibrusError(t("librus_maintenance"))
        if self.uses_email:
            self._sign_in_portal()
        else:
            self._sign_in_synergia()
        if "DZIENNIKSID" not in self.session.cookies:
            raise LibrusError(t("librus_no_cookie"))

    def _sign_in_synergia(self) -> None:
        """Przechodzi ten sam formularz logowania co przeglądarka."""
        s = self.session
        s.get(LOGIN_PAGE, params={"v": "1"}, timeout=self.timeout)
        response = s.post(
            AUTH_URL,
            data={"action": "login", "login": self.login, "pass": self.password},
            timeout=self.timeout,
        )
        try:
            payload = response.json()
        except ValueError:
            raise LibrusError(t("librus_unexpected")) from None
        if payload.get("status") == "error":
            errors = payload.get("errors") or [{}]
            raise LibrusError(errors[0].get("message", t("librus_bad_login")))

        s.get(AUTH_2FA_URL, timeout=self.timeout)

    # --- Konto LIBRUS (e-mail) ---

    def _sign_in_portal(self) -> None:
        code = self._portal_code()
        response = self.session.post(
            PORTAL_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": PORTAL_CLIENT_ID,
                "redirect_uri": PORTAL_REDIRECT,
            },
            timeout=self.timeout,
        )
        portal_token = self._json(response).get("access_token")
        if not portal_token:
            raise LibrusError(t("librus_unexpected"))

        response = self.session.get(
            PORTAL_ACCOUNTS_URL,
            headers={"Authorization": f"Bearer {portal_token}"},
            timeout=self.timeout,
        )
        accounts = [a for a in self._json(response).get("accounts") or [] if a.get("accessToken")]
        if not accounts:
            raise LibrusError(t("librus_no_accounts"))
        synergia_token = accounts[0]["accessToken"]

        response = self.session.post(
            AUTO_LOGIN_URL,
            headers={"Authorization": f"Bearer {synergia_token}"},
            timeout=self.timeout,
        )
        auto_token = self._json(response).get("Token")
        if not auto_token:
            raise LibrusError(t("librus_unexpected"))
        self.session.get(TOKEN_LOGIN_URL.format(token=auto_token), timeout=self.timeout)

    def _portal_code(self) -> str:
        """Loguje na portal.librus.pl i zwraca kod OAuth z przekierowania na app://librus."""
        page = self.session.get(PORTAL_AUTHORIZE_URL, timeout=self.timeout)
        match = re.search(r'name="_token"\s+value="([^"]+)"', page.text) or re.search(
            r'name="csrf-token"\s+content="([^"]+)"', page.text
        )
        if not match:
            raise LibrusError(t("librus_unexpected"))

        response = self.session.post(
            PORTAL_LOGIN_URL,
            data={"email": self.login, "password": self.password, "_token": match.group(1)},
            allow_redirects=False,
            timeout=self.timeout,
        )
        code, response = self._follow_to_code(response)
        if code:
            return code
        # Zalogowano, ale portal wysłał np. na /konto-librus/settings zamiast z powrotem do autoryzacji
        # aplikacji. Tak jak aplikacja mobilna pytamy o autoryzację jeszcze raz, już jako zalogowani.
        response = self.session.get(PORTAL_AUTHORIZE_URL, allow_redirects=False, timeout=self.timeout)
        code, response = self._follow_to_code(response)
        if code:
            return code
        # brak przekierowania z kodem: mówimy, na jakiej stronie się zatrzymało
        title = re.search(r"<title>([^<]*)</title>", response.text or "")
        page = f"{urlparse(response.url or '').path or '?'} ({response.status_code}"
        page += f", {html.unescape(title.group(1)).strip()})" if title else ")"
        raise LibrusError(t("librus_portal_stopped", page=page))

    def _follow_to_code(self, response: requests.Response) -> tuple[str, requests.Response]:
        """Idzie za przekierowaniami portalu, aż trafi na app://librus?code=… (zwraca kod) albo na zwykłą stronę."""
        for _ in range(MAX_REDIRECTS):
            location = response.headers.get("Location")
            if not location or response.status_code not in (301, 302, 303, 307, 308):
                break
            if location.startswith(PORTAL_REDIRECT):
                code = parse_qs(urlparse(location).query).get("code", [""])[0]
                if code:
                    return code, response
                break
            url = urljoin(response.url or PORTAL_URL, location)
            if urlparse(url).path.rstrip("/").endswith("/konto-librus/login"):
                self._raise_login_page(url)
            response = self.session.get(url, allow_redirects=False, timeout=self.timeout)
        return "", response

    def _raise_login_page(self, url: str) -> None:
        """Portal odesłał na stronę logowania: sprawdzamy, czy chce CAPTCHA albo podaje powód."""
        text = self.session.get(url, timeout=self.timeout).text or ""
        if re.search(r'id="recaptcha"|g-recaptcha', text):
            raise LibrusError(t("librus_captcha"))
        reasons = [
            reason for m in re.findall(
                r'class="[^"]*(?:invalid-feedback|form_error|error_message|alert)[^"]*"[^>]*>\s*([^<]{3,200})', text
            ) if (reason := html.unescape(m).strip())
        ]
        message = t("librus_bad_email_login")
        if reasons:
            message += f" ({reasons[0]})"
        raise LibrusError(message)

    @staticmethod
    def _json(response: requests.Response) -> dict:
        try:
            payload = response.json()
        except ValueError:
            raise LibrusError(t("librus_unexpected")) from None
        return payload if isinstance(payload, dict) else {}

    def timetable_html(self, monday: date) -> str:
        """Zwraca surowy HTML planu lekcji dla tygodnia zaczynającego się w poniedziałek."""
        if monday.weekday() != 0:
            raise ValueError(t("librus_monday"))
        week = f"{monday:%Y-%m-%d}_{monday + timedelta(days=6):%Y-%m-%d}"
        response = self.session.post(TIMETABLE_URL, data={"tydzien": week}, timeout=self.timeout)
        response.raise_for_status()
        return response.text

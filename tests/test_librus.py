import unittest
from unittest import mock

from zastepstwa import librus
from zastepstwa.librus import LibrusClient, LibrusError


class FakeResponse:
    def __init__(self, status=200, json=None, text="", location=None, url=""):
        self.status_code = status
        self._json = json
        self.text = text
        self.headers = {"Location": location} if location else {}
        self.url = url

    def json(self):
        if self._json is None:
            raise ValueError("no json")
        return self._json


class FakeSession:
    """Odpowiada na zapytania jak Librus; zapisuje, co dostał."""

    def __init__(self, login_location, accounts=None, login_page=""):
        self.headers = {}
        self.cookies = {}
        self.calls = []
        self.login_location = login_location
        self.login_page = login_page
        self.accounts = accounts if accounts is not None else [{"accessToken": "SYN", "login": "1234567u"}]

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        if url == librus.API_URL:
            return FakeResponse()
        if url == librus.PORTAL_AUTHORIZE_URL:
            return FakeResponse(text='<input type="hidden" name="_token" value="CSRF">')
        if url == "https://portal.librus.pl/oauth2/authorize?resume=1":
            return FakeResponse(status=302, location="app://librus?code=CODE", url=url)
        if url == "https://portal.librus.pl/konto-librus/login":
            return FakeResponse(text=self.login_page, url=url)
        if url == "https://portal.librus.pl/consent":
            return FakeResponse(text="<title>Zgody</title>", url=url)
        if url == librus.PORTAL_ACCOUNTS_URL:
            return FakeResponse(json={"accounts": self.accounts})
        if url == librus.TOKEN_LOGIN_URL.format(token="AUTO"):
            self.cookies["DZIENNIKSID"] = "sid"
            return FakeResponse()
        raise AssertionError(f"unexpected GET {url}")

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        if url == librus.PORTAL_LOGIN_URL:
            return FakeResponse(status=302, location=self.login_location, url=url)
        if url == librus.PORTAL_TOKEN_URL:
            return FakeResponse(json={"access_token": "PORTAL"})
        if url == librus.AUTO_LOGIN_URL:
            return FakeResponse(json={"Token": "AUTO"})
        raise AssertionError(f"unexpected POST {url}")


def client_with(session, login="kid@example.com"):
    client = LibrusClient(login, "secret")
    client.session = session
    return client


class EmailSignInTest(unittest.TestCase):
    def test_login_with_at_sign_uses_portal(self):
        self.assertTrue(LibrusClient("kid@example.com", "x").uses_email)
        self.assertFalse(LibrusClient("1234567u", "x").uses_email)

    def test_full_email_flow_gets_synergia_session(self):
        session = FakeSession("/oauth2/authorize?resume=1")
        client_with(session).sign_in()
        self.assertEqual(session.cookies.get("DZIENNIKSID"), "sid")

        login_post = next(c for c in session.calls if c[1] == librus.PORTAL_LOGIN_URL)
        self.assertEqual(login_post[2]["data"], {"email": "kid@example.com", "password": "secret", "_token": "CSRF"})
        token_post = next(c for c in session.calls if c[1] == librus.PORTAL_TOKEN_URL)
        self.assertEqual(token_post[2]["data"]["code"], "CODE")
        auto = next(c for c in session.calls if c[1] == librus.AUTO_LOGIN_URL)
        self.assertEqual(auto[2]["headers"]["Authorization"], "Bearer SYN")

    def test_wrong_password_redirects_back_to_login(self):
        session = FakeSession("https://portal.librus.pl/konto-librus/login")
        with mock.patch.object(librus, "t", side_effect=lambda key, **kw: key):
            with self.assertRaisesRegex(LibrusError, "librus_bad_email_login"):
                client_with(session).sign_in()

    def test_captcha_on_login_page(self):
        session = FakeSession("https://portal.librus.pl/konto-librus/login", login_page='<div id="recaptcha"></div>')
        with mock.patch.object(librus, "t", side_effect=lambda key, **kw: key):
            with self.assertRaisesRegex(LibrusError, "librus_captcha"):
                client_with(session).sign_in()

    def test_unexpected_page_is_named(self):
        session = FakeSession("/consent")
        with self.assertRaisesRegex(LibrusError, "/consent \\(200, Zgody\\)"):
            client_with(session).sign_in()

    def test_no_linked_synergia_account(self):
        session = FakeSession("/oauth2/authorize?resume=1", accounts=[])
        with mock.patch.object(librus, "t", side_effect=lambda key, **kw: key):
            with self.assertRaisesRegex(LibrusError, "librus_no_accounts"):
                client_with(session).sign_in()


if __name__ == "__main__":
    unittest.main()

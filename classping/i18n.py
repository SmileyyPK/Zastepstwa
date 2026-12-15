"""Teksty interfejsu po angielsku (domyślnie) i po polsku.

Wszystko, co widzi użytkownik (okno, dziennik, błędy, wiadomości na Discordzie, wiersz poleceń),
bierze tekst stąd przez t("klucz"). Treść z Librusa (np. „zastępstwo”, „Sala”) zostaje bez zmian.
Język wybiera się w ustawieniach aplikacji i zapisuje w ~/.classping/config.json.
"""

from __future__ import annotations

DEFAULT_LANGUAGE = "en"
LANGUAGES = {"en": "English", "pl": "Polski"}

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # okno
        "window_title": "ClassPing · Librus substitutions",
        "app_name": "ClassPing",
        "tagline": "Checks your Librus timetable and sends new changes to Discord.",
        "status_running": "Running",
        "status_next": " · next check {time}",
        "status_stopped": "Stopped",
        "last_checked": "LAST {time}",
        "download": "Download",
        "new_version": "New version {version}",
        "footer": "LIBRUS → DISCORD · PASSWORD IN THE SYSTEM KEYCHAIN",
        # ustawienia
        "section_librus": "Librus",
        "section_discord": "Discord",
        "section_schedule": "Schedule",
        "section_changes": "Upcoming changes",
        "section_log": "Log",
        "login": "Login / email",
        "password": "Password",
        "login_placeholder": "Synergia login (1234567u) or LIBRUS account email",
        "password_placeholder": "stored in the keychain",
        "send_test": "Send test",
        "webhook": "Webhook",
        "check_every": "Check every",
        "weeks_ahead": "Weeks ahead",
        "language": "Language",
        "schedule_hint": "Start checks at the chosen interval while the window is open.",
        "interval_15": "15 min",
        "interval_30": "30 min",
        "interval_60": "1 h",
        "interval_120": "2 h",
        "start": "Start",
        "stop": "Stop",
        "check_now": "Check now",
        "save": "Save",
        # lista zmian
        "empty_checked": "No timetable changes",
        "empty_unchecked": "Not checked yet",
        "empty_checked_hint": "New substitutions will show up here and on Discord.",
        "empty_unchecked_hint": "Click “Check now”.",
        "today": "today",
        "tomorrow": "tomorrow",
        "lesson": "lesson {number}",
        "weekdays": "Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday",
        # dziennik
        "log_checking_updates": "Checking for updates…",
        "log_update_found": "Version {version} is available.",
        "log_up_to_date": "You have the latest version ({version}).",
        "log_bad_settings": "Enter your login and a valid webhook URL.",
        "log_need_password": "Enter your password — it will be stored in the system keychain.",
        "log_saved": "Settings saved.",
        "log_sending_test": "Sending a test message…",
        "log_test_sent": "Test message sent to Discord.",
        "log_signing_in": "Signing in to Librus…",
        "log_sent_new": "New changes sent: {count}.",
        "log_nothing_new": "Nothing new.",
        "log_auto_on": "Automatic check every {minutes} min.",
        "log_auto_off": "Automatic checking turned off.",
        "log_language": "Language: English.",
        # Discord
        "discord_subject": "Subject",
        "discord_teacher": "Teacher / room",
        "discord_title": "{kind} — lesson {number}{hours}",
        "discord_new_changes": "🔔 New timetable changes: **{count}**",
        "discord_test": "✅ Webhook works — substitutions will arrive here.",
        "discord_error": "Discord responded {status}: {text}",
        # Librus
        "librus_maintenance": "Librus is down for maintenance. I'll try later.",
        "librus_unexpected": "Unexpected response from Librus while signing in.",
        "librus_bad_login": "Wrong login or password.",
        "librus_bad_email_login": "Wrong email or password for the LIBRUS account.",
        "librus_no_accounts": "No Synergia account is linked to this LIBRUS account.",
        "librus_captcha": "Librus wants a CAPTCHA after failed attempts. Sign in once at portal.librus.pl "
        "in a browser, then try again.",
        "librus_portal_stopped": "LIBRUS account sign-in stopped at an unexpected page: {page}.",
        "librus_no_cookie": "Sign-in failed (no session cookie).",
        "librus_monday": "The week must start on a Monday.",
        "parse_no_timetable": "Timetable not found — the session may have expired.",
        # wiersz poleceń
        "cli_description": "Substitutions from Librus to Discord.",
        "cli_once": "check once without a window and exit",
        "cli_incomplete": "Fill in the settings in the app first (python -m classping).",
        "cli_sent": "Sent {count} new changes.",
        "cli_nothing_new": "No new changes.",
        # aktualizacje
        "update_no_release": "There is no release on GitHub yet.",
        "update_rate_limited": "GitHub is rate limiting requests. Try again later.",
        "update_http_error": "GitHub responded with error {code}.",
        "update_offline": "No connection to GitHub. Check your internet.",
        "update_no_version": "GitHub returned a release without a version number.",
        "update_failed": "Could not check for updates ({error}).",
    },
    "pl": {
        "window_title": "ClassPing · zastępstwa z Librusa",
        "app_name": "ClassPing",
        "tagline": "Sprawdza plan lekcji w Librusie i wysyła nowe zmiany na Discorda.",
        "status_running": "Działa",
        "status_next": " · następne sprawdzenie {time}",
        "status_stopped": "Zatrzymane",
        "last_checked": "OSTATNIO {time}",
        "download": "Pobierz",
        "new_version": "Nowa wersja {version}",
        "footer": "LIBRUS → DISCORD · HASŁO W PĘKU KLUCZY SYSTEMU",
        "section_librus": "Librus",
        "section_discord": "Discord",
        "section_schedule": "Harmonogram",
        "section_changes": "Nadchodzące zmiany",
        "section_log": "Dziennik",
        "login": "Login / e-mail",
        "password": "Hasło",
        "login_placeholder": "login do Synergii (1234567u) lub e-mail Konta LIBRUS",
        "password_placeholder": "zapisane w pęku kluczy",
        "send_test": "Wyślij test",
        "webhook": "Webhook",
        "check_every": "Sprawdzaj co",
        "weeks_ahead": "Tygodnie do przodu",
        "language": "Język",
        "schedule_hint": "Start – sprawdza co wybrany czas, dopóki okno jest otwarte.",
        "interval_15": "15 min",
        "interval_30": "30 min",
        "interval_60": "1 godz.",
        "interval_120": "2 godz.",
        "start": "Start",
        "stop": "Stop",
        "check_now": "Sprawdź teraz",
        "save": "Zapisz",
        "empty_checked": "Brak zmian w planie",
        "empty_unchecked": "Jeszcze nie sprawdzano",
        "empty_checked_hint": "Nowe zastępstwa pojawią się tutaj i na Discordzie.",
        "empty_unchecked_hint": "Kliknij „Sprawdź teraz”.",
        "today": "dziś",
        "tomorrow": "jutro",
        "lesson": "lekcja {number}",
        "weekdays": "poniedziałek,wtorek,środa,czwartek,piątek,sobota,niedziela",
        "log_checking_updates": "Sprawdzam aktualizacje…",
        "log_update_found": "Jest nowa wersja {version}.",
        "log_up_to_date": "Masz najnowszą wersję ({version}).",
        "log_bad_settings": "Podaj login i poprawny adres webhooka.",
        "log_need_password": "Wpisz hasło — zapisze się w pęku kluczy systemu.",
        "log_saved": "Zapisano ustawienia.",
        "log_sending_test": "Wysyłam wiadomość testową…",
        "log_test_sent": "Wiadomość testowa wysłana na Discorda.",
        "log_signing_in": "Loguję się do Librusa…",
        "log_sent_new": "Nowe zmiany wysłane: {count}.",
        "log_nothing_new": "Nic nowego.",
        "log_auto_on": "Automatyczne sprawdzanie co {minutes} min.",
        "log_auto_off": "Automatyczne sprawdzanie wyłączone.",
        "log_language": "Język: polski.",
        "discord_subject": "Przedmiot",
        "discord_teacher": "Nauczyciel / sala",
        "discord_title": "{kind} — lekcja {number}{hours}",
        "discord_new_changes": "🔔 Nowe zmiany w planie lekcji: **{count}**",
        "discord_test": "✅ Webhook działa — tu będą przychodzić zastępstwa.",
        "discord_error": "Discord odpowiedział {status}: {text}",
        "librus_maintenance": "Librus ma przerwę techniczną. Spróbuję później.",
        "librus_unexpected": "Nieoczekiwana odpowiedź Librusa przy logowaniu.",
        "librus_bad_login": "Błędny login lub hasło.",
        "librus_bad_email_login": "Błędny e-mail lub hasło do Konta LIBRUS.",
        "librus_no_accounts": "Do tego Konta LIBRUS nie jest podpięte żadne konto Synergii.",
        "librus_captcha": "Librus chce CAPTCHA po nieudanych próbach. Zaloguj się raz na portal.librus.pl "
        "w przeglądarce i spróbuj ponownie.",
        "librus_portal_stopped": "Logowanie do Konta LIBRUS zatrzymało się na nieoczekiwanej stronie: {page}.",
        "librus_no_cookie": "Logowanie nie powiodło się (brak ciasteczka sesji).",
        "librus_monday": "Tydzień musi zaczynać się w poniedziałek.",
        "parse_no_timetable": "Nie znaleziono planu lekcji — sesja mogła wygasnąć.",
        "cli_description": "ClassPing: zastępstwa z Librusa na Discorda.",
        "cli_once": "sprawdź raz bez okna i zakończ",
        "cli_incomplete": "Najpierw uzupełnij ustawienia w aplikacji (python -m classping).",
        "cli_sent": "Wysłano {count} nowych zmian.",
        "cli_nothing_new": "Brak nowych zmian.",
        "update_no_release": "Na GitHubie nie ma jeszcze żadnego wydania.",
        "update_rate_limited": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
        "update_http_error": "GitHub odpowiedział błędem {code}.",
        "update_offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "update_no_version": "GitHub zwrócił wydanie bez numeru wersji.",
        "update_failed": "Nie udało się sprawdzić aktualizacji ({error}).",
    },
}

_language = DEFAULT_LANGUAGE


def normalize(language: object) -> str:
    """Znany kod języka albo angielski (np. stary plik ustawień bez klucza „language”)."""
    return language if isinstance(language, str) and language in STRINGS else DEFAULT_LANGUAGE


def set_language(language: object) -> str:
    global _language
    _language = normalize(language)
    return _language


def get_language() -> str:
    return _language


def t(key: str, **kwargs: object) -> str:
    """Tekst w bieżącym języku; brakujący klucz bierzemy z angielskiego."""
    text = STRINGS[_language].get(key) or STRINGS[DEFAULT_LANGUAGE][key]
    return text.format(**kwargs) if kwargs else text


def weekdays() -> list[str]:
    """Nazwy dni tygodnia od poniedziałku."""
    return t("weekdays").split(",")

<div align="center">

# 🔔 Zastępstwa

**Zastępstwa i odwołane lekcje z Librusa prosto na Twojego Discorda.**

Aplikacja w Pythonie, która co godzinę zagląda do planu lekcji w Librusie Synergia
i wysyła powiadomienie przez webhook, gdy pojawi się coś nowego dla Twojej klasy.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![requests](https://img.shields.io/badge/requests-HTTP-2C5BB4)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-scraping-4B8BBE)
![Discord](https://img.shields.io/badge/Discord-webhook-5865F2?logo=discord&logoColor=white)
![customtkinter](https://img.shields.io/badge/customtkinter-UI-1F6AA5)

</div>

---

## ✨ Co potrafi

| | Funkcja | Opis |
|---|---|---|
| 🔐 | **Logowanie do Librusa** | Przechodzi ten sam formularz co przeglądarka (`requests.Session`). |
| 🕵️ | **Web scraping planu lekcji** | `BeautifulSoup` wyszukuje lekcje oznaczone jako *zastępstwo*, *odwołane* itp. |
| 💬 | **Powiadomienia na Discordzie** | Kolorowe karty (embedy): dzień, godzina, przedmiot, nauczyciel, sala. |
| 🧠 | **Bez spamu** | Pamięta, o czym już powiadomiło — każda zmiana przychodzi tylko raz. |
| 🖥️ | **Aplikacja okienkowa** | Ustawienia, test webhooka, „Sprawdź teraz”, lista nadchodzących zmian i log. |
| ⏱️ | **Automatyczne sprawdzanie** | Co 15 min / 30 min / 1 godz. / 2 godz. — Ty wybierasz. |
| 🔑 | **Hasło w pęku kluczy** | Hasło trafia do systemowego sejfu (`keyring`), nigdy do pliku ani repozytorium. |
| 🤖 | **Tryb bez okna** | `--once` do uruchamiania z crona albo harmonogramu zadań. |

## 📸 Jak to wygląda na Discordzie

```
🔔 Nowe zmiany w planie lekcji: 2
┃ Zastępstwo — lekcja 1 (08:00–08:45)          🟧
┃ 📅 wtorek, 08.12
┃ Przedmiot: Fizyka   Nauczyciel / sala: Jan Kowalski (s. 21)
┃
┃ Odwołane — lekcja 2 (08:50–09:35)            🟥
┃ 📅 poniedziałek, 07.12
┃ Przedmiot: Historia   Nauczyciel / sala: Ewa Wiśniewska (s. 5)
```

## 📥 Pobierz

Gotowe wersje, bez instalowania Pythona ani Xcode, są w [Releases](https://github.com/SmileyyPK/zastepstwa/releases/latest) i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [Zastepstwa-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-macOS-AppleSilicon.zip) |
| macOS – Intel | [Zastepstwa-macOS-Intel.zip](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-macOS-Intel.zip) |
| Windows 10/11 | [Zastepstwa-Windows.exe](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-Windows.exe) |

Aplikacje nie są podpisane płatnym certyfikatem Apple ani Microsoft, więc przy pierwszym uruchomieniu system zapyta o zgodę: na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windows **Więcej informacji → Uruchom mimo to**.

## 🚀 Instalacja

Potrzebny jest Python 3.10+ z Tk (na macOS: `brew install python-tk@3.12`).

```bash
git clone https://github.com/SmileyyPK/zastepstwa.git
cd zastepstwa
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## 🔗 Webhook na Discordzie

1. Na swoim serwerze: **Ustawienia kanału → Integracje → Webhooki → Nowy webhook**.
2. Kliknij **Kopiuj adres URL webhooka**.
3. Wklej go w aplikacji i kliknij **🧪 Test webhooka**.

> 💡 Najlepiej załóż prywatny serwer albo kanał tylko dla siebie — plan lekcji to Twoje dane.

## 🛠️ Użycie

```bash
python -m zastepstwa          # aplikacja okienkowa
python -m zastepstwa --once   # jedno sprawdzenie bez okna
```

W aplikacji wpisz **login do Synergii** (np. `1234567u`), hasło i adres webhooka,
kliknij **💾 Zapisz**, a potem włącz **Sprawdzaj automatycznie**.

Sprawdzanie w tle bez otwartego okna (cron, co godzinę):

```cron
0 * * * * cd ~/zastepstwa && .venv/bin/python -m zastepstwa --once
```

## ⚙️ Jak to działa

```
 ┌──────────┐  requests   ┌─────────────────┐  BeautifulSoup  ┌──────────────┐
 │  Librus  │ ──────────▶ │ HTML planu lekcji│ ──────────────▶ │ lista zmian  │
 └──────────┘             └─────────────────┘                 └──────┬───────┘
                                                                      │ tylko nowe
                                                                      ▼
                                                              ┌──────────────┐
                                                              │   Discord    │
                                                              └──────────────┘
```

1. `librus.py` loguje się do Librusa i pobiera stronę planu lekcji na bieżący i kolejne tygodnie.
2. `parser.py` szuka w tabeli `table.plan-lekcji` komórek z etykietą `div.plan-lekcji-info`
   i czyta szczegóły z dymka (atrybut `title`).
3. `checker.py` odrzuca to, o czym już było powiadomienie (`~/.zastepstwa/seen.json`).
4. `discord.py` wysyła nowe zmiany jako embedy.

## 🧠 Czego się tu nauczysz

- **`requests`** — sesje, ciasteczka, formularze POST, odpowiedzi JSON.
- **`BeautifulSoup`** — selektory CSS (`select`, `select_one`), atrybuty, czyszczenie tekstu.
- **Webhooki** — jak jednym POST-em wysłać wiadomość na Discorda.
- **`customtkinter` + `threading`** — nowoczesne okno, które nie zamarza podczas pracy sieci.
- **Bezpieczeństwo** — hasła w `keyring`, pliki z uprawnieniami `600`, sekrety poza gitem.

## 📁 Struktura projektu

```
zastepstwa/
├── __main__.py   # start: okno albo --once
├── app.py        # interfejs (customtkinter)
├── librus.py     # logowanie i pobieranie planu (requests)
├── parser.py     # scraping zmian (BeautifulSoup)
├── checker.py    # nowe zmiany -> Discord
├── discord.py    # webhook i embedy
└── storage.py    # ustawienia, keyring, seen.json
tests/
├── fixtures/plan_lekcji.html
└── test_*.py
```

## 🧪 Testy

```bash
python -m unittest -v
```

## ⚠️ Dobre praktyki

- Korzystaj z **własnego** konta i nie sprawdzaj częściej niż co 15 minut — to nie obciąża Librusa.
- Nie udostępniaj adresu webhooka — każdy, kto go zna, może pisać na Twój kanał.
- Librus nie ma oficjalnego API dla uczniów. Gdy zmieni wygląd strony, parser może wymagać poprawki.

## 📄 Licencja

MIT – możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze. Pełna treść jest w pliku [LICENSE](LICENSE).

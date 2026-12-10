<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="Ikona Zastępstw">
</p>

<h1 align="center">Zastępstwa</h1>

<p align="center">
  <b>Zastępstwa i odwołane lekcje z Librusa prosto na Twojego Discorda.</b><br>
  Aplikacja regularnie zagląda do planu lekcji w Librusie Synergia i wysyła powiadomienie, gdy pojawi się coś nowego.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/zastepstwa/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/zastepstwa?label=wydanie&color=ff2a3d" alt="Najnowsze wydanie"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 i 11">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/BeautifulSoup-scraping-4B8BBE" alt="BeautifulSoup">
  <img src="https://img.shields.io/badge/Discord-webhook-5865F2?logo=discord&logoColor=white" alt="Discord">
  <a href="https://github.com/SmileyyPK/zastepstwa/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/zastepstwa/actions/workflows/tests.yml/badge.svg" alt="Testy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-blue" alt="Licencja MIT"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · wszystkie moje aplikacje w jednym miejscu
</p>

---

## W skrócie

| Krok | Co robisz |
|:---:|---|
| **1** | Tworzysz webhook na swoim kanale Discorda i wklejasz jego adres do aplikacji. |
| **2** | Wpisujesz login i hasło do Librusa Synergia i klikasz **💾 Zapisz**. |
| **3** | Włączasz **Sprawdzaj automatycznie** (co 15 min – 2 godz.). |

Od teraz każde zastępstwo i odwołana lekcja przychodzi na Discorda jako kolorowa karta, i to tylko raz.
Hasło leży w systemowym pęku kluczy, nie w pliku.

## Spis treści

- [Funkcje](#funkcje)
- [Jak to wygląda na Discordzie](#jak-to-wygląda-na-discordzie)
- [Pobierz](#-pobierz)
- [Pierwsze uruchomienie](#pierwsze-uruchomienie)
- [Jak używać](#jak-używać)
- [Prywatność i bezpieczeństwo](#prywatność-i-bezpieczeństwo)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Jak to działa (architektura)](#jak-to-działa-architektura)
- [Wydawanie nowej wersji](#wydawanie-nowej-wersji)
- [Odinstalowanie](#odinstalowanie)
- [Licencja](#licencja)

## Funkcje

| | Funkcja | Opis |
|---|---|---|
| 🔐 | **Logowanie do Librusa** | Przechodzi ten sam formularz co przeglądarka (`requests.Session`). |
| 🕵️ | **Czytanie planu lekcji** | `BeautifulSoup` wyszukuje lekcje oznaczone jako *zastępstwo*, *odwołane* itp. |
| 💬 | **Powiadomienia na Discordzie** | Kolorowe karty (embedy): dzień, godzina, przedmiot, nauczyciel, sala. |
| 🧠 | **Bez spamu** | Pamięta, o czym już powiadomiło, więc każda zmiana przychodzi tylko raz. |
| 🖥️ | **Okno aplikacji** | Ustawienia, test webhooka, „Sprawdź teraz”, lista nadchodzących zmian i log. |
| ⏱️ | **Automatyczne sprawdzanie** | Co 15 min, 30 min, 1 godz. albo 2 godz. |
| 🔑 | **Hasło w pęku kluczy** | Hasło trafia do systemowego sejfu (`keyring`), nigdy do pliku ani repozytorium. |
| 🔔 | **Powiadomienie o aktualizacji** | Przy starcie i raz na dobę sprawdza na GitHubie, czy jest nowa wersja. Gdy jest, w nagłówku pojawia się przycisk **Pobierz**. Kliknij numer wersji w stopce, by sprawdzić od razu. |
| 🤖 | **Tryb bez okna** | `--once` do uruchamiania z crona albo Harmonogramu zadań. |

## Jak to wygląda na Discordzie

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

Gotowe wersje, bez instalowania Pythona, są w [Releases](https://github.com/SmileyyPK/zastepstwa/releases/latest)
i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [Zastepstwa-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-macOS-AppleSilicon.zip) |
| macOS – Intel | [Zastepstwa-macOS-Intel.zip](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-macOS-Intel.zip) |
| Windows 10 i 11 | [Zastepstwa-Windows.exe](https://github.com/SmileyyPK/zastepstwa/releases/latest/download/Zastepstwa-Windows.exe) |

## Pierwsze uruchomienie

1. **Ostrzeżenie systemu.** Aplikacja nie jest podpisana płatnym certyfikatem, więc za pierwszym razem:
   na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windowsie
   **Więcej informacji → Uruchom mimo to**.
2. **Webhook na Discordzie.** Na swoim serwerze: **Ustawienia kanału → Integracje → Webhooki → Nowy webhook**,
   a potem **Kopiuj adres URL webhooka**. Wklej go w aplikacji i kliknij **🧪 Test webhooka**.
3. **Logowanie.** Wpisz **login do Synergii** (np. `1234567u`) i hasło, kliknij **💾 Zapisz**.
4. **macOS może zapytać o dostęp do pęku kluczy** przy zapisie hasła. Zgódź się (**Zawsze zezwalaj**).

> 💡 Najlepiej załóż prywatny serwer albo kanał tylko dla siebie: plan lekcji to Twoje dane.

## Jak używać

- **Sprawdź teraz** – jedno sprawdzenie od razu. Wynik widać w liście nadchodzących zmian i w logu.
- **Sprawdzaj automatycznie** – sprawdzanie co wybrany czas, dopóki aplikacja działa.

Sprawdzanie bez okna (np. z crona co godzinę):

```cron
0 * * * * cd ~/zastepstwa && .venv/bin/python -m zastepstwa --once
```

Na Windowsie to samo ustawisz w **Harmonogramie zadań** (`Zastepstwa-Windows.exe --once`).

## Prywatność i bezpieczeństwo

- 🔑 **Hasło** jest tylko w systemowym pęku kluczy (Pęk kluczy na macOS, Menedżer poświadczeń na Windowsie).
- 📂 **Ustawienia i lista wysłanych zmian** leżą w `~/.zastepstwa/` z uprawnieniami `600` (tylko Ty).
- 🌐 **Połączenia:** Librus (logowanie i plan lekcji), Twój webhook na Discordzie i jedno zapytanie do
  `api.github.com` o najnowszą wersję aplikacji (bez żadnych Twoich danych). Automatyczne sprawdzanie
  aktualizacji wyłączysz zmienną środowiskową `SMILEYY_NO_UPDATE_CHECK=1`.
- 🔗 **Nie udostępniaj adresu webhooka:** każdy, kto go zna, może pisać na Twój kanał.
- 🤝 Korzystaj z **własnego** konta i nie sprawdzaj częściej niż co 15 minut, żeby nie obciążać Librusa.
- To nie jest aplikacja firmy Librus.

## Rozwiązywanie problemów

**Błąd logowania**
- Sprawdź login (z literą na końcu, np. `1234567u`) i hasło: zaloguj się nimi na stronie Synergii.

**Nic nie przychodzi na Discorda**
- Kliknij **🧪 Test webhooka**. Jeśli test nie dochodzi, skopiuj adres webhooka jeszcze raz.
- Zmiany, o których już było powiadomienie, nie przychodzą drugi raz. Lista wysłanych jest w `~/.zastepstwa/seen.json`.

**Zmiany przestały być wykrywane**
- Librus nie ma oficjalnego API dla uczniów. Gdy zmieni wygląd strony planu, czytanie planu może wymagać
  poprawki. Zgłoś to w [Issues](https://github.com/SmileyyPK/zastepstwa/issues).

## Budowanie ze źródeł

**Wymagania:** Python 3.10+ z Tk (na macOS: `brew install python-tk@3.12`).

```bash
git clone https://github.com/SmileyyPK/zastepstwa.git
cd zastepstwa
python3.12 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m zastepstwa          # aplikacja okienkowa
python -m zastepstwa --once   # jedno sprawdzenie bez okna
python -m unittest -v         # testy
```

Wersja do pobrania: `pip install pyinstaller` i `python packaging/build.py`.

Testy sprawdzają czytanie planu lekcji na zapisanej stronie z Librusa (`tests/fixtures/plan_lekcji.html`),
wybieranie tylko nowych zmian i budowanie kart na Discorda.

## Jak to działa (architektura)

```
zastepstwa/
├── __main__.py   // start: okno albo --once
├── app.py        // interfejs (customtkinter)
├── librus.py     // logowanie i pobieranie planu (requests)
├── parser.py     // czytanie zmian z planu (BeautifulSoup)
├── checker.py    // nowe zmiany → Discord
├── discord.py    // webhook i embedy
├── storage.py    // ustawienia, keyring, seen.json
└── updates.py    // sprawdzanie aktualizacji (GitHub Releases)
```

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
2. `parser.py` szuka w tabeli `table.plan-lekcji` komórek z etykietą `div.plan-lekcji-info` i czyta szczegóły
   z dymka (atrybut `title`).
3. `checker.py` odrzuca to, o czym już było powiadomienie (`~/.zastepstwa/seen.json`).
4. `discord.py` wysyła nowe zmiany jako embedy.

Sieć działa w osobnym wątku (`threading`), więc okno nie zamarza podczas sprawdzania.

`updates.py` pobiera `releases/latest` z API GitHuba, porównuje numer wersji z tagiem, z którego zbudowano
aplikację, i wybiera plik dla Twojego systemu. Uruchomiona ze źródeł aplikacja sprawdza aktualizacje tylko
po kliknięciu numeru wersji.

## Wydawanie nowej wersji

Workflow [`release.yml`](.github/workflows/release.yml) buduje wersje na macOS (Apple Silicon i Intel)
i Windows, testuje spakowaną aplikację i publikuje pliki w Releases:

```bash
git tag v1.1.1
git push --tags
```

## Odinstalowanie

1. Wyłącz **Sprawdzaj automatycznie** i zamknij aplikację (usuń też wpis z crona albo Harmonogramu zadań, jeśli był).
2. Usuń `Zastepstwa.app` z **Aplikacji** albo plik `Zastepstwa-Windows.exe`.
3. Usuń ustawienia: folder `~/.zastepstwa`.
4. Usuń hasło z pęku kluczy (Pęk kluczy / Menedżer poświadczeń, wpis „zastepstwa-librus”).

## Licencja

[MIT](LICENSE): możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze.

---

<p align="center">Zrobione przez <a href="https://smileyypk.github.io">Smileyy</a> · więcej aplikacji na <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>

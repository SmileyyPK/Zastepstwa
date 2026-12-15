<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="ClassPing icon">
</p>

<h1 align="center">ClassPing</h1>

<p align="center">
  <b>Substitutions and cancelled lessons from Librus, straight to your Discord.</b><br>
  The app regularly checks your Librus Synergia timetable and sends a notification whenever something new shows up.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/ClassPing/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/ClassPing?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/BeautifulSoup-scraping-4B8BBE" alt="BeautifulSoup">
  <img src="https://img.shields.io/badge/Discord-webhook-5865F2?logo=discord&logoColor=white" alt="Discord">
  <img src="https://img.shields.io/badge/language-English%20%7C%20Polski-63636c" alt="English and Polish">
  <a href="https://github.com/SmileyyPK/ClassPing/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/ClassPing/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · all my apps in one place
</p>

---

## At a glance

| Step | What you do |
|:---:|---|
| **1** | Create a webhook in your Discord channel and paste its URL into the app. |
| **2** | Enter your Librus Synergia login **or** your LIBRUS account email, the password, and click **Save**. |
| **3** | Pick how often to check (15 min – 2 h) and click **Start**. |

From then on every substitution and cancelled lesson arrives on Discord as a coloured card, and only once.
The password lives in the system keychain, not in a file.

## Contents

- [✨ Features](#-features)
- [What it looks like on Discord](#what-it-looks-like-on-discord)
- [📥 Download](#-download)
- [First launch](#first-launch)
- [How to use](#how-to-use)
- [Settings](#settings)
- [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Releasing a new version](#releasing-a-new-version)
- [Uninstall](#uninstall)
- [License](#license)

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🔐 | **Librus sign-in** | Synergia login (`1234567u`) or LIBRUS account email: the same sign-in a browser or the mobile app uses (`requests.Session`). |
| 🕵️ | **Timetable reading** | `BeautifulSoup` finds lessons marked as *zastępstwo* (substitution), *odwołane* (cancelled) and so on. |
| 💬 | **Discord notifications** | Coloured cards (embeds): day, time, subject, teacher, room. |
| 🧠 | **No spam** | Remembers what it has already reported, so every change arrives only once. |
| 🖥️ | **App window** | Settings, webhook test, **Check now**, a list of upcoming changes and a log. |
| ⏱️ | **Automatic checks** | Every 15 min, 30 min, 1 h or 2 h while the window is open. |
| 🔑 | **Password in the keychain** | The password goes to the system vault (macOS: `security` tool, Windows: `keyring`), never to a file or the repository. |
| 🌍 | **English or Polish** | The interface is in English by default; switch to Polish under **Language** in the settings. |
| 🔔 | **Update notice** | At startup and once a day it checks GitHub for a new version. If there is one, **Update now** appears in the header: the app downloads it, checks it, replaces itself and opens again. Click the version number in the footer to check right away. |
| 🤖 | **Headless mode** | `--once` for running from cron or Task Scheduler. |

## What it looks like on Discord

```
🔔 New timetable changes: 2
┃ Zastępstwo — lesson 1 (08:00–08:45)          🟧
┃ 📅 Tuesday, 08.12
┃ Subject: Fizyka   Teacher / room: Jan Kowalski (s. 21)
┃
┃ Odwołane — lesson 2 (08:50–09:35)            🟥
┃ 📅 Monday, 07.12
┃ Subject: Historia   Teacher / room: Ewa Wiśniewska (s. 5)
```

The change type, subject, teacher and extra fields come from Librus and stay in Polish. The rest of the card
follows the app language (with Polish selected: *lekcja*, *wtorek*, *Przedmiot*…).

## 📥 Download

Ready-made builds, no Python required, are in [Releases](https://github.com/SmileyyPK/ClassPing/releases/latest)
and on [smileyypk.github.io](https://smileyypk.github.io):

| System | File |
|---|---|
| macOS – Apple Silicon (M1 and newer) | [ClassPing-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/ClassPing/releases/latest/download/ClassPing-macOS-AppleSilicon.zip) |
| macOS – Intel | [ClassPing-macOS-Intel.zip](https://github.com/SmileyyPK/ClassPing/releases/latest/download/ClassPing-macOS-Intel.zip) |
| Windows 10 and 11 | [ClassPing-Windows.exe](https://github.com/SmileyyPK/ClassPing/releases/latest/download/ClassPing-Windows.exe) |

## First launch

1. **System warning.** The app is not signed with a paid certificate, so the first time:
   on macOS go to **System Settings → Privacy & Security → Open Anyway**, on Windows click
   **More info → Run anyway**.
2. **Discord webhook.** On your server: **Edit Channel → Integrations → Webhooks → New Webhook**,
   then **Copy Webhook URL**. Paste it into the app and click **Send test**.
3. **Sign-in.** Enter your **Synergia login** (e.g. `1234567u`) **or** the **email of your LIBRUS account**
   (the one used in the Librus mobile app), then the password, and click **Save**. With an email the app
   uses the first Synergia account linked to that LIBRUS account.
4. **macOS keychain.** The password is saved with the system `security` tool, so new versions read it
   without asking for the “login” keychain password. Updating from 1.5.0 or older asks **once** to move
   the old entry: click **Always Allow**.

> 💡 Best to use a private server or a channel just for you: your timetable is your data.

## How to use

- **Check now** – one check right away. The result shows up in the list of upcoming changes and in the log.
- **Start / Stop** – checks at the chosen interval while the app is running.

Checking without a window (e.g. from cron every hour):

```cron
0 * * * * cd ~/classping && .venv/bin/python -m classping --once
```

On Windows set up the same thing in **Task Scheduler** (`ClassPing-Windows.exe --once`).

## Settings

| Setting | What it does |
|---|---|
| **Login / Password** | Synergia login or LIBRUS account email (anything with `@` is treated as an email). The password is stored in the system keychain. |
| **Webhook** | Discord webhook URL that receives the notifications. |
| **Check every** | 15 min, 30 min, 1 h or 2 h. |
| **Weeks ahead** | How many weeks (1–3, starting with the current one) to scan. |
| **Language** | **English** (default) or **Polski**. Applies immediately and is saved right away. |

Settings are stored in `~/.classping/config.json` (the language as `"language": "en"` or `"pl"`).

**Started from [SmileyyHub](https://github.com/SmileyyPK/SmileyyHub).** The hub passes `--language en|pl`
(saved like the **Language** switch) and, for **Open full settings**, `--settings`: the window opens, the three
settings cards flash red and the cursor goes to the first empty field. `--once` works as before.

## Privacy and security

- 🔑 **The password** is only in the system keychain (Keychain on macOS, Credential Manager on Windows).
- 📂 **Settings and the list of sent changes** live in `~/.classping/` with `600` permissions (only you).
- 🌐 **Connections:** Librus (sign-in and timetable), your Discord webhook and a single request to
  `api.github.com` for the latest app version (without any of your data). Turn off automatic update
  checks with the environment variable `SMILEYY_NO_UPDATE_CHECK=1`.
- 🔗 **Don't share the webhook URL:** anyone who knows it can post to your channel.
- 🤝 Use **your own** account and don't check more often than every 15 minutes, so you don't load Librus.
- This is not an app made by Librus.

## Troubleshooting

**It used to be called Zastępstwa**
- Version 1.7.0 renamed the app to ClassPing. On first start it moves your settings and the list of sent changes
  from `~/.zastepstwa` to `~/.classping`. The saved password stays where it was (keychain entries
  “zastepstwa-librus”), so you don't have to type it again.
- A cron job or scheduled task with the old command needs the new one: `python -m classping --once` or
  `ClassPing-Windows.exe --once`. After an in-app update the file may still be called `Zastepstwa.app` /
  `Zastepstwa-Windows.exe`; you can rename it. Releases after 1.7.0 no longer include a copy under the old file name, so Zastępstwa itself won't find new versions: download ClassPing once from Releases.

**Sign-in error**
- Synergia login: check it (with the letter at the end, e.g. `1234567u`) and the password by signing in on the Synergia website.
- LIBRUS account email: check it by signing in at portal.librus.pl. The Synergia password from school does not work here.
- “No Synergia account is linked”: add your Synergia account to the LIBRUS account (portal or mobile app) first.
- “Librus wants a CAPTCHA”: after several failed attempts the portal asks for a CAPTCHA. Sign in once at
  portal.librus.pl in a browser, then click **Check now** again.
- “Stopped at an unexpected page”: the portal shows something to accept (e.g. new terms). Sign in at
  portal.librus.pl in a browser, accept it, and try again. The page name in the message helps with a bug report.

**macOS asks for the “login” keychain password**
- Only once after updating from 1.5.0 or older: click **Always Allow**. Later versions don't ask.

**Nothing arrives on Discord**
- Click **Send test**. If the test doesn't arrive, copy the webhook URL again.
- Changes that were already reported are not sent a second time. The list of sent changes is in `~/.classping/seen.json`.

**Changes are no longer detected**
- Librus has no official API for students. When it changes the timetable page layout, the parser may need
  a fix. Report it in [Issues](https://github.com/SmileyyPK/ClassPing/issues).

## Build from source

**Requirements:** Python 3.10+ with Tk (on macOS: `brew install python-tk@3.12`).

```bash
git clone https://github.com/SmileyyPK/ClassPing.git
cd ClassPing
python3.12 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m classping          # windowed app
python -m classping --once   # one check without a window
python -m unittest -v         # tests
```

Downloadable build: `pip install pyinstaller` and `python packaging/build.py`.

The tests check timetable parsing on a saved Librus page (`tests/fixtures/plan_lekcji.html`),
picking only new changes, the LIBRUS-account email sign-in (with a fake Librus), building the Discord cards in both languages, the update checker and the
translations (English default, every key in both languages, the language saved in the settings).

## Architecture

```
classping/
├── __main__.py   // start: window or --once
├── app.py        // interface (customtkinter)
├── ui.py         // colours, fonts and custom widgets
├── i18n.py       // interface texts in English and Polish
├── librus.py     // sign-in (Synergia login or LIBRUS email) and timetable download
├── parser.py     // reading changes from the timetable (BeautifulSoup)
├── checker.py    // new changes → Discord
├── discord.py    // webhook and embeds
├── storage.py    // settings, keyring, seen.json
└── updates.py    // update check (GitHub Releases)
└── selfupdate.py  // one-click update: verified download, swap after quitting, restart
```

```
 ┌──────────┐  requests   ┌──────────────────┐  BeautifulSoup  ┌──────────────┐
 │  Librus  │ ──────────▶ │  timetable HTML  │ ──────────────▶ │ list of      │
 └──────────┘             └──────────────────┘                 │ changes      │
                                                               └──────┬───────┘
                                                                      │ only new
                                                                      ▼
                                                              ┌──────────────┐
                                                              │   Discord    │
                                                              └──────────────┘
```

1. `librus.py` signs in to Librus (a login goes through the Synergia form; an email goes through portal.librus.pl OAuth, takes the token of the linked Synergia account and turns it into a Synergia session) and downloads the timetable page for the current and following weeks.
2. `parser.py` looks in `table.plan-lekcji` for cells labelled with `div.plan-lekcji-info` and reads the details
   from the tooltip (`title` attribute).
3. `checker.py` drops what has already been reported (`~/.classping/seen.json`).
4. `discord.py` sends the new changes as embeds.

Networking runs in a separate thread (`threading`), so the window doesn't freeze while checking.

`i18n.py` holds every interface text in an `en` and a `pl` dictionary; `t("key")` returns the text in the
current language. Switching the language rebuilds the window and keeps what you typed and the log.

`updates.py` fetches `releases/latest` from the GitHub API, compares the version with the tag the app was
built from and picks the file for your system. When run from source, the app checks for updates only
when you click the version number.

## Releasing a new version

The [`release.yml`](.github/workflows/release.yml) workflow builds macOS (Apple Silicon and Intel)
and Windows versions, tests the packaged app and publishes the files in Releases:

```bash
git tag v1.3.0
git push --tags
```

## Uninstall

1. Click **Stop** and close the app (also remove the cron or Task Scheduler entry, if you made one).
2. Delete `ClassPing.app` from **Applications** or the `ClassPing-Windows.exe` file.
3. Delete the settings: the `~/.classping` folder.
4. Remove the password from the keychain: on macOS entries “zastepstwa-librus-mac” and “zastepstwa-librus”
   in Keychain Access, on Windows “zastepstwa-librus” in Credential Manager.

## License

[MIT](LICENSE): you may use, change and distribute this code as long as you keep the author notice.

---

<p align="center">Made by <a href="https://smileyypk.github.io">Smileyy</a> · more apps at <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>

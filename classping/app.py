"""Aplikacja okienkowa (customtkinter) w wyglądzie strony smileyy. – czarnym z czerwonym akcentem."""

from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from datetime import date, datetime, timedelta

import customtkinter as ctk

from . import APP_NAME, REPO, __version__, i18n, selfupdate, ui, updates
from .checker import check
from .discord import send_test
from .i18n import t
from .parser import Change
from .storage import Config, load_config, save_config
from .ui import BG, BG_2, DIM, ERROR_TEXT, ICON_BG, MUTED, OK, PANEL, RED, RED_SOFT, TEXT, font

INTERVALS = (15, 30, 60, 120)  # minuty; podpisy w i18n jako interval_<minuty>
# Znacznik w dzienniku: (znak, kolor znaku)
LOG_MARKS = {"info": ("›", DIM), "ok": ("✓", TEXT), "warn": ("!", RED), "error": ("×", RED)}
PAD = 32  # margines okna
UPDATE_EVERY_MS = 24 * 60 * 60 * 1000  # okno sprawdza Librusa całymi dniami, aktualizacje raz na dobę


class App(ctk.CTk):
    def __init__(self) -> None:
        ui.apply_theme()  # czcionki i kolory strony – przed utworzeniem okna
        super().__init__(fg_color=BG)
        ui.style_window(self)
        self.geometry("1020x730")  # wysokość mieści wiersz „Język”
        self.minsize(960, 670)

        self.config_data = load_config()
        i18n.set_language(self.config_data.language)
        selfupdate.language = i18n.get_language
        self._job: str | None = None
        self._next_at: datetime | None = None
        self._last_at: datetime | None = None  # tylko do wyświetlania („ostatnio 12:15”)
        self._busy = False
        self._update_release: updates.Release | None = None
        self._update_skipped = ""
        self._update_visible = False
        self._changes: list[Change] | None = None  # ostatnio pobrane (None = jeszcze nie sprawdzano)
        self._log_entries: list[tuple[str, str, str]] = []  # (godzina, rodzaj, treść) – do odbudowy okna

        self._build_ui()
        self._fill_form()
        self._update_status()
        if self.config_data.is_complete():
            self.auto_switch.select()
            self._toggle_auto()
        if updates.auto_check_allowed():
            self.after(3000, self._check_updates)

    # ---------- wygląd ----------

    def _build_ui(self) -> None:
        """Składa całe okno w bieżącym języku (także po zmianie języka)."""
        self.title(t("window_title"))
        self._build_header()
        self._build_footer()
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=PAD, pady=(0, 18))
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)
        left = ctk.CTkFrame(body, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsw", padx=(0, 20))
        right = ctk.CTkFrame(body, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")

        self._build_settings(left)
        self._build_actions(left)
        self._build_changes(right)
        self._build_log(right)

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=PAD, pady=(22, 0))
        header.grid_columnconfigure(1, weight=1)

        self._icon = ui.app_icon(self, ctk.ScalingTracker.get_window_scaling(self))
        tk.Label(header, image=self._icon, bg=BG, bd=0, highlightthickness=0).grid(
            row=0, column=0, rowspan=2, sticky="nw", padx=(0, 14), pady=(6, 0)
        )
        title = ctk.CTkFrame(header, fg_color="transparent")
        title.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(title, text=t("app_name"), font=font(30, bold=True), text_color=TEXT, height=38).pack(side="left")
        ctk.CTkLabel(title, text=".", font=font(30, bold=True), text_color=RED, height=38).pack(side="left")
        ctk.CTkLabel(
            header,
            text=t("tagline"),
            font=font(13),
            text_color=MUTED,
            height=20,
        ).grid(row=1, column=1, sticky="w")

        # Status po prawej: „● Działa · następne sprawdzenie 12:30” albo „● Zatrzymane”
        chip = ctk.CTkFrame(header, fg_color=PANEL, border_width=1, border_color=ui.LINE_2, corner_radius=15)
        chip.grid(row=0, column=3, rowspan=2, sticky="ne", pady=(6, 0))
        self.status_dot = ctk.CTkLabel(chip, text="●", font=font(11, mono=True), text_color=DIM, height=22)
        self.status_dot.pack(side="left", padx=(14, 6), pady=4)
        self.status_label = ctk.CTkLabel(chip, text="", font=font(11, mono=True), text_color=MUTED, height=22)
        self.status_label.pack(side="left", padx=(0, 14), pady=4)

        # pigułka „nowa wersja” obok statusu: pokazywana dopiero, gdy GitHub ma nowsze wydanie
        self.update_bar = ctk.CTkFrame(header, fg_color=RED_SOFT, border_width=1, border_color=ui.RED_LINE,
                                       corner_radius=15)
        self.update_text = ctk.CTkLabel(self.update_bar, text="", font=font(11, mono=True), text_color=TEXT,
                                        height=22)
        self.update_text.pack(side="left", padx=(14, 8), pady=4)
        self.update_button = ctk.CTkButton(self.update_bar, text=selfupdate.t("install"), command=self._download_update,
                                           width=120, height=22, corner_radius=11, fg_color=RED, hover_color=ui.RED_HOVER,
                                           text_color=ui.ON_RED, font=font(11, bold=True))
        self.update_button.pack(side="left", pady=4)
        ctk.CTkButton(self.update_bar, text="×", command=self._skip_update, width=22, height=22, corner_radius=11,
                      fg_color="transparent", hover_color=ui.RED_SOFT_HOVER, text_color=MUTED,
                      font=font(13, bold=True)).pack(side="left", padx=(4, 6), pady=4)

        ui.separator(self).pack(fill="x", padx=PAD, pady=(18, 18))

    def _build_settings(self, parent: ctk.CTkFrame) -> None:
        def section(number: str, title: str) -> tuple[ctk.CTkFrame, ctk.CTkFrame]:
            box = ui.card(parent)
            box.pack(fill="x", pady=(0, 12))
            self.settings_cards.append(box)
            box.grid_columnconfigure(1, weight=1)
            head = ctk.CTkFrame(box, fg_color="transparent")
            head.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 10))
            ui.section_label(head, number, title).pack(side="left")
            return box, head

        def row(box: ctk.CTkFrame, r: int, label: str, widget: tk.Misc, last: bool = False) -> None:
            pady = (0, 18 if last else 8)
            ctk.CTkLabel(box, text=label, font=font(13), text_color=MUTED, anchor="w", width=124).grid(
                row=r, column=0, sticky="w", padx=(20, 8), pady=pady
            )
            widget.grid(row=r, column=1, sticky="ew", padx=(0, 20), pady=pady)

        self.settings_cards: list[ctk.CTkFrame] = []
        librus, _ = section("01", t("section_librus"))
        self.login_entry = ui.entry(librus, placeholder_text=t("login_placeholder"))
        self.password_entry = ui.entry(librus, show="•", placeholder_text=t("password_placeholder"))
        row(librus, 1, t("login"), self.login_entry)
        row(librus, 2, t("password"), self.password_entry, last=True)

        discord, head = section("02", t("section_discord"))
        ui.ghost_button(head, t("send_test"), self._test_webhook, height=28, size=12, width=96).pack(side="right")
        self.webhook_entry = ui.entry(discord, placeholder_text="https://discord.com/api/webhooks/…")
        row(discord, 1, t("webhook"), self.webhook_entry, last=True)

        schedule, _ = section("03", t("section_schedule"))
        self._intervals = {t(f"interval_{m}"): m for m in INTERVALS}  # podpis -> minuty
        self.interval_menu = ui.Segmented(schedule, values=list(self._intervals))
        self.weeks_menu = ui.Segmented(schedule, values=["1", "2", "3"])
        self.language_menu = ui.Segmented(schedule, values=list(i18n.LANGUAGES.values()),
                                          command=self._change_language)
        self.language_menu.set(i18n.LANGUAGES[i18n.get_language()])
        row(schedule, 1, t("check_every"), self.interval_menu)
        row(schedule, 2, t("weeks_ahead"), self.weeks_menu)
        row(schedule, 3, t("language"), self.language_menu)
        ctk.CTkLabel(
            schedule,
            text=t("schedule_hint"),
            font=font(11, mono=True),
            text_color=DIM,
            anchor="w",
            height=18,
        ).grid(row=4, column=0, columnspan=2, sticky="w", padx=20, pady=(8, 18))

    def _build_actions(self, parent: ctk.CTkFrame) -> None:
        bar = ctk.CTkFrame(parent, fg_color="transparent")
        bar.pack(side="bottom", fill="x")  # przyciski równo z dołem dziennika
        self.auto_switch = ui.StartButton(bar, command=self._toggle_auto)
        self.auto_switch.pack(side="left", fill="x", expand=True)
        self.check_button = ui.ghost_button(bar, t("check_now"), self._check_now, width=136)
        self.check_button.pack(side="left", padx=(10, 0))
        ui.ghost_button(bar, t("save"), self._save, width=92).pack(side="left", padx=(10, 0))

    def _build_changes(self, parent: ctk.CTkFrame) -> None:
        box = ui.card(parent)
        box.pack(fill="both", expand=True)
        head = ctk.CTkFrame(box, fg_color="transparent")
        head.pack(fill="x", padx=20, pady=(16, 12))
        ui.section_label(head, "04", t("section_changes")).pack(side="left")
        self.last_label = ctk.CTkLabel(head, text="", font=font(11, mono=True), text_color=DIM, height=18)
        self.last_label.pack(side="right")
        ui.separator(box).pack(fill="x", padx=1)
        self.changes_frame = ctk.CTkScrollableFrame(
            box, fg_color=PANEL, corner_radius=0, border_width=0,
            scrollbar_button_color=PANEL, scrollbar_button_hover_color=ui.LINE_2,
        )
        self.changes_frame.pack(fill="both", expand=True, padx=6, pady=(0, 10))
        self._show_changes(self._changes)

    def _build_log(self, parent: ctk.CTkFrame) -> None:
        box = ui.card(parent)
        box.pack(fill="x", pady=(14, 0))
        head = ctk.CTkFrame(box, fg_color="transparent")
        head.pack(fill="x", padx=20, pady=(14, 4))
        ui.section_label(head, "05", t("section_log")).pack(side="left")
        log_font = font(12, mono=True)
        line = log_font.metrics("linespace") + 4  # + spacing1 i spacing3
        self.log_box = ctk.CTkTextbox(
            box, height=5 * line + 6, corner_radius=0, border_width=0, fg_color=PANEL, text_color=MUTED,
            font=log_font, wrap="word", spacing1=2, spacing3=2, padx=0, pady=0,
            scrollbar_button_color=PANEL, scrollbar_button_hover_color=ui.LINE_2,
        )  # wysokość = pełne wiersze, żeby u góry nie było uciętej linijki
        self.log_box.pack(fill="x", padx=(12, 8), pady=(0, 12))
        self.log_box.tag_config("time", foreground=DIM)
        self.log_box.tag_config("message", foreground=MUTED)
        self.log_box.tag_config("error_text", foreground=ERROR_TEXT)
        for kind, (_, color) in LOG_MARKS.items():
            self.log_box.tag_config(kind, foreground=color)
        # zawinięta treść zaczyna się pod treścią, nie pod godziną
        self.log_box.tag_config("line", lmargin2=log_font.measure("00:00:00  ›  "))
        self.log_box.configure(state="disabled")

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(self, fg_color=BG_2, corner_radius=0, border_width=0)
        footer.pack(side="bottom", fill="x")
        ui.separator(footer).pack(side="top", fill="x")
        row = ctk.CTkFrame(footer, fg_color="transparent")
        row.pack(fill="x", padx=PAD, pady=7)
        ctk.CTkLabel(
            row, text=t("footer"), font=font(11, mono=True),
            text_color=DIM, height=18,
        ).pack(side="left")
        # numer wersji: kliknięcie sprawdza aktualizacje
        self.version_label = ctk.CTkLabel(row, text=f"v{__version__}", font=font(11, mono=True), text_color=DIM,
                                          height=18, cursor="hand2")
        self.version_label.pack(side="right")
        self.version_label.bind("<Button-1>", lambda _: self._check_updates(manual=True))
        self.version_label.bind("<Enter>", lambda _: self.version_label.configure(text_color=RED))
        self.version_label.bind("<Leave>", lambda _: self.version_label.configure(text_color=DIM))

    # ---------- aktualizacje ----------

    def _check_updates(self, manual: bool = False) -> None:
        """Pyta GitHuba w tle; wynik odbiera pętla okna (tkinter nie lubi innych wątków)."""
        if manual:
            self._log(t("log_checking_updates"))
        box: list = []
        updates.check_in_background(REPO, APP_NAME, __version__, lambda found, error: box.append((found, error)))

        def poll() -> None:
            if not box:
                self.after(300, poll)
                return
            found, error = box[0]
            if found and (manual or found.version != self._update_skipped):
                self._show_update(found)
            if manual:
                if found:
                    self._log(t("log_update_found", version=found.version), "ok")
                elif error:
                    self._log(error, "error")
                else:
                    self._log(t("log_up_to_date", version=__version__), "ok")
            else:
                self.after(UPDATE_EVERY_MS, self._check_updates)

        self.after(300, poll)

    def _show_update(self, release: updates.Release) -> None:
        self._update_release = release
        self._update_visible = True
        self.update_text.configure(text=t("new_version", version=release.version))
        self.update_bar.grid(row=0, column=2, rowspan=2, sticky="ne", padx=(0, 10), pady=(6, 0))

    def _download_update(self) -> None:
        """Pobiera nową wersję, podmienia aplikację i uruchamia ją ponownie (bez możliwości: przeglądarka)."""
        release = self._update_release
        if not release:
            return
        events: list = []  # wyniki z wątku aktualizacji odbiera pętla okna
        started = selfupdate.update_or_open(release, webbrowser.open, lambda text: events.append(("status", text)),
                                            lambda: events.append(("quit", "")),
                                            on_failed=lambda text: events.append(("failed", text)))
        if not started:
            self._update_visible = False
            self.update_bar.grid_forget()
            return
        self.update_button.configure(state="disabled")

        def poll() -> None:
            while events:
                kind, text = events.pop(0)
                if kind == "quit":
                    self.destroy()
                    return
                self.update_text.configure(text=text)
                if kind == "failed":
                    self.update_button.configure(state="normal")
                    return
            self.after(200, poll)

        poll()

    def _skip_update(self) -> None:
        if self._update_release:
            self._update_skipped = self._update_release.version
        self._update_visible = False
        self.update_bar.grid_forget()

    def _show_password_placeholder(self) -> None:
        """Po zapisaniu pole hasła znów pokazuje „zapisane w pęku kluczy”.

        customtkinter robi to sam tylko w polu, które miało już fokus; nie ruszamy pola, w którym ktoś pisze.
        """
        try:
            focused = str(self.focus_get() or "")
        except KeyError:  # fokus w oknie spoza tkintera
            focused = ""
        if not focused.startswith(str(self.password_entry)):
            self.password_entry.configure(placeholder_text=t("password_placeholder"))

    def _update_status(self) -> None:
        """Kropka i tekst statusu w nagłówku + godzina ostatniego sprawdzenia nad listą."""
        if self._job:
            text = t("status_running")
            if self._next_at:
                text += t("status_next", time=f"{self._next_at:%H:%M}")
            self.status_dot.configure(text_color=OK)
        else:
            text = t("status_stopped")
            self.status_dot.configure(text_color=DIM)
        self.status_label.configure(text=text)
        self.last_label.configure(text=t("last_checked", time=f"{self._last_at:%H:%M}") if self._last_at else "")

    def _show_changes(self, changes: list[Change] | None) -> None:
        for child in self.changes_frame.winfo_children():
            child.destroy()
        if not changes:
            self._show_empty(checked=changes is not None)
            return
        day = None
        for change in changes:  # parser zwraca je posortowane po dniu i numerze lekcji
            if change.date != day:
                day = change.date
                ctk.CTkLabel(
                    self.changes_frame, text=self._day_label(change.date), font=font(11, mono=True),
                    text_color=DIM, anchor="w", height=18,
                ).pack(fill="x", padx=14, pady=(14, 2))
            else:
                ui.separator(self.changes_frame).pack(fill="x", padx=14)
            self._change_row(change)

    def _show_empty(self, checked: bool) -> None:
        box = ctk.CTkFrame(self.changes_frame, fg_color="transparent")
        box.pack(expand=True, pady=(70, 20))
        title = ctk.CTkFrame(box, fg_color="transparent")
        title.pack()
        heading = t("empty_checked") if checked else t("empty_unchecked")
        ctk.CTkLabel(title, text=heading, font=font(20, bold=True), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(title, text=".", font=font(20, bold=True), text_color=RED).pack(side="left")
        text = t("empty_checked_hint") if checked else t("empty_unchecked_hint")
        ctk.CTkLabel(box, text=text, font=font(13), text_color=MUTED).pack(pady=(4, 0))

    @staticmethod
    def _day_label(iso_date: str) -> str:
        """2026-12-09 -> „WEDNESDAY 09.12 · TODAY” (po polsku „ŚRODA 09.12 · DZIŚ”)."""
        try:
            day = datetime.strptime(iso_date, "%Y-%m-%d").date()
        except ValueError:
            return iso_date.upper()
        label = f"{i18n.weekdays()[day.weekday()]} {day:%d.%m}"
        delta = (day - date.today()).days
        if delta in (0, 1):
            label += " · " + (t("today"), t("tomorrow"))[delta]
        return label.upper()

    def _change_row(self, change: Change) -> None:
        """Wiersz listy: numer lekcji w kwadracie, przedmiot, szczegóły i odznaka rodzaju zmiany."""
        cancelled = change.kind == "odwołane"
        substitution = change.kind == "zastępstwo"
        row = ctk.CTkFrame(self.changes_frame, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=10)
        ctk.CTkLabel(
            row, text=str(change.lesson_no), width=36, height=36, corner_radius=9,
            fg_color=RED_SOFT if substitution else ICON_BG, text_color=RED if substitution else MUTED,
            font=font(14, bold=True, mono=True),
        ).pack(side="left")
        ui.badge(row, change.kind, red=substitution).pack(side="right", padx=(10, 0))
        texts = ctk.CTkFrame(row, fg_color="transparent")
        texts.pack(side="left", fill="x", expand=True, padx=(14, 0))
        ctk.CTkLabel(
            texts, text=change.subject or "—", anchor="w", height=20,
            font=font(14, bold=True, overstrike=cancelled), text_color=DIM if cancelled else TEXT,
        ).pack(fill="x")
        if change.time_from and change.time_to:
            details = [f"{change.time_from}–{change.time_to}"]
        else:  # bez godzin – numer lekcji słownie
            details = [t("lesson", number=change.lesson_no)]
        if change.teacher:
            details.append(change.teacher)
        ctk.CTkLabel(
            texts, text=" · ".join(details), anchor="w", height=18, font=font(12), text_color=DIM
        ).pack(fill="x")

    def _log(self, message: str, kind: str = "info") -> None:
        """Wiersz dziennika: godzina, znacznik (› ✓ ! ×) i treść; błędy na czerwono."""
        entry = (f"{datetime.now():%H:%M:%S}", kind, message)
        self._log_entries = self._log_entries[-199:] + [entry]
        self._write_log(*entry)

    def _write_log(self, time: str, kind: str, message: str) -> None:
        mark = LOG_MARKS[kind][0]
        self.log_box.configure(state="normal")
        if self.log_box.index("end-1c") != "1.0":  # nowy wiersz bez pustej linijki na końcu
            self.log_box.insert("end", "\n")
        self.log_box.insert("end", f"{time}  ", ("time", "line"))
        self.log_box.insert("end", f"{mark}  ", (kind, "line"))
        self.log_box.insert("end", message, ("error_text" if kind == "error" else "message", "line"))
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    # ---------- formularz ----------

    def _fill_form(self, login: str | None = None, webhook: str | None = None, password: str = "",
                   minutes: int | None = None, weeks: str | None = None) -> None:
        """Wypełnia formularz zapisanymi ustawieniami (albo tym, co było wpisane przed zmianą języka)."""
        c = self.config_data
        login = c.login if login is None else login
        webhook = c.webhook_url if webhook is None else webhook
        # puste pola zostawiamy w spokoju – insert("") w customtkinter chowa podpowiedź (placeholder)
        if login:
            self.login_entry.insert(0, login)
        if webhook:
            self.webhook_entry.insert(0, webhook)
        if password:
            self.password_entry.insert(0, password)
        minutes = c.interval_minutes if minutes is None else minutes
        label = next((k for k, v in self._intervals.items() if v == minutes), t("interval_60"))
        self.interval_menu.set(label)
        self.weeks_menu.set(weeks or str(c.weeks_ahead))

    # ---------- SmileyyHub: --settings ----------

    def show_settings(self) -> None:
        """Ustawienia są w lewej kolumnie: pokazujemy okno, podświetlamy karty i ustawiamy kursor na pierwszym
        pustym polu (bez danych logowania aplikacja nic nie sprawdzi)."""
        self.deiconify()
        self.lift()
        self.focus_force()
        for entry in (self.login_entry, self.password_entry, self.webhook_entry):
            if not entry.get().strip():
                entry.focus_set()
                break
        self._blink_settings(6)

    def _blink_settings(self, left: int) -> None:
        color = RED if left % 2 == 0 and left > 0 else ui.LINE
        for card in self.settings_cards:
            if card.winfo_exists():
                card.configure(border_color=color)
        if left > 0:
            self.after(260, lambda: self._blink_settings(left - 1))

    def _change_language(self, label: str) -> None:
        """Zapisuje wybrany język i od razu przebudowuje okno; wpisane dane i dziennik zostają."""
        language = next(code for code, name in i18n.LANGUAGES.items() if name == label)
        if language == i18n.get_language():
            return
        form = {
            "login": self.login_entry.get(),
            "webhook": self.webhook_entry.get(),
            "password": self.password_entry.get(),
            "minutes": self._intervals.get(self.interval_menu.get()),
            "weeks": self.weeks_menu.get(),
        }
        self.config_data.language = i18n.set_language(language)
        save_config(self.config_data)
        for child in self.winfo_children():
            child.destroy()
        self._build_ui()
        self._fill_form(**form)
        if self._job:
            self.auto_switch.select()
        if self._busy:
            self.check_button.configure(state="disabled")
        if self._update_visible and self._update_release:
            self._show_update(self._update_release)
        for entry in self._log_entries:
            self._write_log(*entry)
        self._update_status()
        self._log(t("log_language"))

    def _save(self) -> bool:
        login = self.login_entry.get().strip()
        webhook = self.webhook_entry.get().strip()
        password = self.password_entry.get()
        if not login or not webhook.startswith("https://"):
            self._log(t("log_bad_settings"), "warn")
            return False
        self.config_data = Config(
            login=login,
            webhook_url=webhook,
            interval_minutes=self._intervals[self.interval_menu.get()],
            weeks_ahead=int(self.weeks_menu.get()),
            language=i18n.get_language(),
        )
        save_config(self.config_data, password or None)
        self.password_entry.delete(0, "end")
        self._show_password_placeholder()
        if not self.config_data.password:
            self._log(t("log_need_password"), "warn")
            return False
        self._log(t("log_saved"), "ok")
        return True

    # ---------- praca w tle ----------

    def _run_in_background(self, work, on_done) -> None:
        """Sieć działa w osobnym wątku, żeby okno się nie zawieszało."""
        if self._busy:
            return
        self._busy = True
        self.check_button.configure(state="disabled")

        def target() -> None:
            try:
                result, error = work(), None
            except Exception as exc:  # pokazujemy każdy błąd w logu
                result, error = None, exc
            self.after(0, lambda: self._finish(on_done, result, error))

        threading.Thread(target=target, daemon=True).start()

    def _finish(self, on_done, result, error) -> None:
        self._busy = False
        self.check_button.configure(state="normal")
        if error is not None:
            self._log(str(error), "error")
        else:
            on_done(result)

    def _test_webhook(self) -> None:
        if self._save():
            self._log(t("log_sending_test"))
            self._run_in_background(
                lambda: send_test(self.config_data.webhook_url),
                lambda _: self._log(t("log_test_sent"), "ok"),
            )

    def _check_now(self) -> None:
        if not self._save():
            return
        self._log(t("log_signing_in"))

        def done(result) -> None:
            new, all_changes = result
            self._changes = all_changes
            self._show_changes(all_changes)
            self._log(t("log_sent_new", count=len(new)) if new else t("log_nothing_new"), "ok")
            self._last_at = datetime.now()
            self._update_status()

        self._run_in_background(lambda: check(self.config_data), done)

    def _toggle_auto(self) -> None:
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        if self.auto_switch.get():
            if not self.config_data.is_complete() and not self._save():
                self.auto_switch.deselect()
                return
            self._log(t("log_auto_on", minutes=self.config_data.interval_minutes))
            self._tick()
        else:
            self._update_status()
            self._log(t("log_auto_off"))

    def _tick(self) -> None:
        minutes = self.config_data.interval_minutes
        self._next_at = datetime.now() + timedelta(minutes=minutes)
        self._job = self.after(minutes * 60 * 1000, self._tick)
        self._update_status()
        self._check_now()


def run(open_settings: bool = False) -> None:
    app = App()
    if open_settings:
        app.after(400, app.show_settings)
    app.mainloop()

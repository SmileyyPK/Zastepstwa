"""Aplikacja okienkowa (customtkinter)."""

from __future__ import annotations

import threading
from datetime import datetime, timedelta

import customtkinter as ctk

from .checker import check
from .discord import WEEKDAYS, send_test
from .parser import Change
from .storage import Config, load_config, save_config

INTERVALS = {"15 min": 15, "30 min": 30, "1 godz.": 60, "2 godz.": 120}
KIND_COLORS = {"zastępstwo": "#F5A623", "odwołane": "#E74C3C"}


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")
        self.title("Zastępstwa z Librusa")
        self.geometry("620x720")
        self.minsize(520, 600)

        self.config_data = load_config()
        self._job: str | None = None
        self._next_at: datetime | None = None
        self._busy = False

        self._build_header()
        self._build_settings()
        self._build_actions()
        self._build_changes()
        self._build_log()

        self._fill_form()
        if self.config_data.is_complete():
            self.auto_switch.select()
            self._toggle_auto()

    # ---------- wygląd ----------

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(18, 6))
        ctk.CTkLabel(header, text="🔔 Zastępstwa", font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="Sprawdza plan lekcji w Librusie i wysyła nowe zmiany na Discorda.",
            text_color=("gray35", "gray65"),
        ).pack(anchor="w")

    def _build_settings(self) -> None:
        box = ctk.CTkFrame(self, corner_radius=12)
        box.pack(fill="x", padx=20, pady=8)
        box.grid_columnconfigure(1, weight=1)

        def row(r: int, label: str, widget: ctk.CTkBaseClass) -> None:
            ctk.CTkLabel(box, text=label).grid(row=r, column=0, sticky="w", padx=(14, 10), pady=6)
            widget.grid(row=r, column=1, sticky="ew", padx=(0, 14), pady=6)

        self.login_entry = ctk.CTkEntry(box, placeholder_text="login do Synergii, np. 1234567u")
        self.password_entry = ctk.CTkEntry(box, show="•", placeholder_text="zapisane w pęku kluczy")
        self.webhook_entry = ctk.CTkEntry(box, placeholder_text="https://discord.com/api/webhooks/…")
        self.interval_menu = ctk.CTkSegmentedButton(box, values=list(INTERVALS))
        self.weeks_menu = ctk.CTkSegmentedButton(box, values=["1", "2", "3"])

        row(0, "Login Librus", self.login_entry)
        row(1, "Hasło", self.password_entry)
        row(2, "Webhook Discord", self.webhook_entry)
        row(3, "Sprawdzaj co", self.interval_menu)
        row(4, "Tygodnie do przodu", self.weeks_menu)

    def _build_actions(self) -> None:
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=4)
        ctk.CTkButton(bar, text="💾 Zapisz", width=100, command=self._save).pack(side="left")
        ctk.CTkButton(bar, text="🧪 Test webhooka", width=130, command=self._test_webhook).pack(side="left", padx=8)
        self.check_button = ctk.CTkButton(bar, text="🔄 Sprawdź teraz", width=130, command=self._check_now)
        self.check_button.pack(side="left")

        status = ctk.CTkFrame(self, fg_color="transparent")
        status.pack(fill="x", padx=20, pady=(8, 0))
        self.auto_switch = ctk.CTkSwitch(status, text="Sprawdzaj automatycznie", command=self._toggle_auto)
        self.auto_switch.pack(side="left")
        self.status_label = ctk.CTkLabel(status, text="", text_color=("gray35", "gray65"))
        self.status_label.pack(side="right")

    def _build_changes(self) -> None:
        ctk.CTkLabel(self, text="Nadchodzące zmiany", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=20, pady=(14, 4)
        )
        self.changes_frame = ctk.CTkScrollableFrame(self, height=220, corner_radius=12)
        self.changes_frame.pack(fill="both", expand=True, padx=20)
        self._show_changes(None)

    def _build_log(self) -> None:
        self.log_box = ctk.CTkTextbox(self, height=90, corner_radius=12, font=ctk.CTkFont(family="Menlo", size=12))
        self.log_box.pack(fill="x", padx=20, pady=(10, 18))
        self.log_box.configure(state="disabled")

    def _show_changes(self, changes: list[Change] | None) -> None:
        for child in self.changes_frame.winfo_children():
            child.destroy()
        if not changes:
            text = "Kliknij „Sprawdź teraz”." if changes is None else "Brak zmian w planie. 🎉"
            ctk.CTkLabel(self.changes_frame, text=text, text_color=("gray40", "gray60")).pack(pady=20)
            return
        for change in changes:
            card = ctk.CTkFrame(self.changes_frame, corner_radius=10)
            card.pack(fill="x", pady=4, padx=2)
            color = KIND_COLORS.get(change.kind, "#5865F2")
            ctk.CTkLabel(
                card, text=f" {change.kind} ", fg_color=color, text_color="white", corner_radius=6
            ).pack(side="left", padx=10, pady=10)
            day = datetime.strptime(change.date, "%Y-%m-%d") if change.date else None
            when = f"{WEEKDAYS[day.weekday()]} {day:%d.%m}" if day else change.date
            ctk.CTkLabel(
                card,
                text=f"{when} · lekcja {change.lesson_no}\n{change.subject} — {change.teacher}",
                justify="left",
                anchor="w",
            ).pack(side="left", fill="x", expand=True)

    def _log(self, message: str) -> None:
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"{datetime.now():%H:%M:%S}  {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    # ---------- formularz ----------

    def _fill_form(self) -> None:
        c = self.config_data
        self.login_entry.insert(0, c.login)
        self.webhook_entry.insert(0, c.webhook_url)
        label = next((k for k, v in INTERVALS.items() if v == c.interval_minutes), "1 godz.")
        self.interval_menu.set(label)
        self.weeks_menu.set(str(c.weeks_ahead))

    def _save(self) -> bool:
        login = self.login_entry.get().strip()
        webhook = self.webhook_entry.get().strip()
        password = self.password_entry.get()
        if not login or not webhook.startswith("https://"):
            self._log("⚠️  Podaj login i poprawny adres webhooka.")
            return False
        self.config_data = Config(
            login=login,
            webhook_url=webhook,
            interval_minutes=INTERVALS[self.interval_menu.get()],
            weeks_ahead=int(self.weeks_menu.get()),
        )
        save_config(self.config_data, password or None)
        self.password_entry.delete(0, "end")
        if not self.config_data.password:
            self._log("⚠️  Wpisz hasło — zapisze się w pęku kluczy systemu.")
            return False
        self._log("💾 Zapisano ustawienia.")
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
            self._log(f"❌ {error}")
        else:
            on_done(result)

    def _test_webhook(self) -> None:
        if self._save():
            self._log("Wysyłam wiadomość testową…")
            self._run_in_background(
                lambda: send_test(self.config_data.webhook_url),
                lambda _: self._log("✅ Wiadomość testowa wysłana na Discorda."),
            )

    def _check_now(self) -> None:
        if not self._save():
            return
        self._log("Loguję się do Librusa…")

        def done(result) -> None:
            new, all_changes = result
            self._show_changes(all_changes)
            self._log(f"✅ Nowe zmiany wysłane: {len(new)}." if new else "✅ Nic nowego.")
            status = f"Ostatnio: {datetime.now():%H:%M}"
            if self._job and self._next_at:
                status += f"  ·  następne: {self._next_at:%H:%M}"
            self.status_label.configure(text=status)

        self._run_in_background(lambda: check(self.config_data), done)

    def _toggle_auto(self) -> None:
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        if self.auto_switch.get():
            if not self.config_data.is_complete() and not self._save():
                self.auto_switch.deselect()
                return
            self._log(f"⏱️  Automatyczne sprawdzanie co {self.config_data.interval_minutes} min.")
            self._tick()
        else:
            self.status_label.configure(text="")
            self._log("⏸️  Automatyczne sprawdzanie wyłączone.")

    def _tick(self) -> None:
        minutes = self.config_data.interval_minutes
        self._next_at = datetime.now() + timedelta(minutes=minutes)
        self._job = self.after(minutes * 60 * 1000, self._tick)
        self._check_now()


def run() -> None:
    App().mainloop()

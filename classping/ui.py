"""Wygląd zgodny ze stroną smileyy. (https://smileyypk.github.io): czarne tło, czerwony akcent,
Space Grotesk + JetBrains Mono. Tylko ciemny motyw.

Tu są kolory, czcionki i kilka własnych kontrolek; app.py składa z nich okno.
"""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from typing import Callable

import customtkinter as ctk

from . import fonts
from .i18n import t

ASSETS = Path(__file__).resolve().parent / "assets"

# Kolory strony (takie same jak w style.css)
BG = "#070708"  # tło okna
BG_2 = "#0c0c0e"  # stopka
PANEL = "#101012"  # karty
PANEL_2 = "#151518"  # pola wpisywania, hover
LINE = "#1c1c1f"  # cienkie obramowania
LINE_2 = "#2e2e31"  # mocniejsze obramowania, obrys przycisku „ghost”
TEXT = "#f5f5f6"
MUTED = "#a1a1aa"
DIM = "#63636c"
RED = "#ff2a3d"
RED_HOVER = "#ff4757"
RED_2 = "#d10022"
RED_SOFT = "#26090c"  # tło czerwonej odznaki
RED_SOFT_HOVER = "#330c11"
RED_LINE = "#7a1520"  # obrys czerwonej odznaki
OK = "#22c55e"  # tylko kropka statusu „działa”
ERROR_TEXT = "#fca5ad"
ON_RED = "#0a0a0a"  # tekst na czerwonym (i białym) tle
ICON_BG = "#1a1a1d"  # kwadrat z ikoną/numerem w wierszu listy

# Kolory wszystkich kontrolek customtkinter – żeby nigdzie nie wyszedł domyślny niebieski
_THEME = {
    "CTk": {"fg_color": BG},
    "CTkToplevel": {"fg_color": BG},
    "CTkFrame": {"fg_color": PANEL, "top_fg_color": PANEL_2, "border_color": LINE, "corner_radius": 16},
    "CTkButton": {
        "fg_color": RED, "hover_color": RED_HOVER, "border_color": LINE_2,
        "text_color": ON_RED, "text_color_disabled": DIM, "corner_radius": 12,
    },
    "CTkLabel": {"text_color": TEXT},
    "CTkEntry": {
        "fg_color": PANEL_2, "border_color": LINE_2, "text_color": TEXT,
        "placeholder_text_color": DIM, "border_width": 1, "corner_radius": 12,
    },
    "CTkCheckBox": {
        "fg_color": RED, "border_color": LINE_2, "hover_color": RED_HOVER,
        "checkmark_color": ON_RED, "text_color": TEXT, "text_color_disabled": DIM,
    },
    "CTkSwitch": {
        "fg_color": LINE_2, "progress_color": RED, "button_color": TEXT,
        "button_hover_color": "#ffffff", "text_color": TEXT, "text_color_disabled": DIM,
    },
    "CTkRadioButton": {
        "fg_color": RED, "border_color": LINE_2, "hover_color": RED_HOVER,
        "text_color": TEXT, "text_color_disabled": DIM,
    },
    "CTkProgressBar": {"fg_color": LINE_2, "progress_color": RED, "border_color": LINE_2},
    "CTkSlider": {"fg_color": LINE_2, "progress_color": RED, "button_color": TEXT, "button_hover_color": "#ffffff"},
    "CTkOptionMenu": {
        "fg_color": PANEL_2, "button_color": PANEL_2, "button_hover_color": LINE_2,
        "text_color": TEXT, "text_color_disabled": DIM,
    },
    "CTkComboBox": {
        "fg_color": PANEL_2, "border_color": LINE_2, "button_color": LINE_2,
        "button_hover_color": DIM, "text_color": TEXT, "text_color_disabled": DIM,
    },
    "CTkScrollbar": {"button_color": LINE_2, "button_hover_color": DIM},
    "CTkSegmentedButton": {
        "fg_color": PANEL_2, "selected_color": TEXT, "selected_hover_color": TEXT,
        "unselected_color": PANEL_2, "unselected_hover_color": LINE, "text_color": MUTED,
        "text_color_disabled": DIM,
    },
    "CTkTextbox": {
        "fg_color": PANEL, "border_color": LINE, "text_color": MUTED,
        "scrollbar_button_color": LINE_2, "scrollbar_button_hover_color": DIM,
    },
    "CTkScrollableFrame": {"label_fg_color": PANEL_2},
    "DropdownMenu": {"fg_color": PANEL_2, "hover_color": LINE_2, "text_color": TEXT},
}


def apply_theme() -> None:
    """Czcionki + ciemny motyw ze strony. Wywołaj PRZED utworzeniem okna (ctk.CTk())."""
    fonts.load_fonts()
    ctk.set_appearance_mode("dark")
    theme = ctk.ThemeManager.theme
    for widget, values in _THEME.items():
        theme.setdefault(widget, {}).update(values)
    theme.setdefault("CTkFont", {}).update({"family": fonts.sans(), "size": 13, "weight": "normal"})


def style_window(window: ctk.CTk) -> None:
    """Rzeczy, których nie da się ustawić w motywie: zaznaczenie tekstu, pasek tytułu, ikona okna."""
    window.option_add("*selectBackground", RED_LINE)
    window.option_add("*selectForeground", TEXT)
    if sys.platform == "darwin":
        try:  # ciemny pasek tytułu także przy jasnym motywie systemu
            window.tk.call("::tk::unsupported::MacWindowStyle", "appearance", window._w, "darkaqua")
        except tk.TclError:
            pass
    elif sys.platform == "win32":
        try:  # własna ikona zamiast niebieskiej ikony customtkinter
            window.iconbitmap(str(ASSETS / "icon.ico"))
        except tk.TclError:
            pass


def font(size: int = 13, bold: bool = False, mono: bool = False, overstrike: bool = False) -> ctk.CTkFont:
    """Space Grotesk (albo JetBrains Mono dla etykiet i liczb). Tk zna tylko wagi normal/bold."""
    return ctk.CTkFont(
        family=fonts.mono() if mono else fonts.sans(),
        size=size,
        weight="bold" if bold else "normal",
        overstrike=overstrike,
    )


def app_icon(master: tk.Misc, scale: float = 1.0) -> tk.PhotoImage:
    """Ikona aplikacji ~32 px (większa przy powiększeniu ekranu w Windows)."""
    size = min((32, 48, 64), key=lambda s: abs(s - 32 * scale))
    return tk.PhotoImage(master=master, file=str(ASSETS / f"icon-{size}.png"))


# ---------- kontrolki ----------


def card(master: tk.Misc, **kwargs) -> ctk.CTkFrame:
    """Karta jak na stronie: tło panel, obrys 1 px, duże zaokrąglenie."""
    return ctk.CTkFrame(master, fg_color=PANEL, border_width=1, border_color=LINE, corner_radius=16, **kwargs)


def section_label(master: tk.Misc, number: str, title: str) -> ctk.CTkFrame:
    """Etykieta sekcji jak na stronie: czerwony numer + nazwa WIELKIMI literami (mono)."""
    row = ctk.CTkFrame(master, fg_color="transparent")
    ctk.CTkLabel(row, text=number, font=font(11, bold=True, mono=True), text_color=RED, height=18).pack(side="left")
    ctk.CTkLabel(row, text=title.upper(), font=font(11, mono=True), text_color=DIM, height=18).pack(
        side="left", padx=(10, 0)
    )
    return row


def separator(master: tk.Misc, color: str = LINE) -> ctk.CTkFrame:
    return ctk.CTkFrame(master, height=1, fg_color=color, corner_radius=0, border_width=0)


def entry(master: tk.Misc, **kwargs) -> ctk.CTkEntry:
    """Pole tekstowe; po kliknięciu czerwony obrys."""
    field = ctk.CTkEntry(
        master, height=38, corner_radius=12, border_width=1, fg_color=PANEL_2, border_color=LINE_2,
        text_color=TEXT, placeholder_text_color=DIM, font=font(13), **kwargs,
    )
    field.bind("<FocusIn>", lambda _e: field.configure(border_color=RED))
    field.bind("<FocusOut>", lambda _e: field.configure(border_color=LINE_2))
    return field


def primary_button(master: tk.Misc, text: str, command: Callable | None = None, **kwargs) -> ctk.CTkButton:
    """Czerwona pigułka z czarnym tekstem (jak „Download apps” na stronie)."""
    return ctk.CTkButton(
        master, text=text, command=command, height=42, corner_radius=21, border_width=0,
        fg_color=RED, hover_color=RED_HOVER, text_color=ON_RED, text_color_disabled=RED_2,
        font=font(14, bold=True), **kwargs,
    )


def ghost_button(
    master: tk.Misc, text: str, command: Callable | None = None, height: int = 42, size: int = 13, **kwargs
) -> ctk.CTkButton:
    """Przezroczysta pigułka z cienkim obrysem; po najechaniu obrys jaśnieje."""
    button = ctk.CTkButton(
        master, text=text, command=command, height=height, corner_radius=height // 2, border_width=1,
        fg_color="transparent", hover_color=PANEL_2, border_color=LINE_2, text_color=TEXT,
        text_color_disabled=DIM, font=font(size, bold=True), **kwargs,
    )

    def enter(_event) -> None:
        if button.cget("state") != "disabled":
            button.configure(border_color=TEXT)

    button.bind("<Enter>", enter)
    button.bind("<Leave>", lambda _e: button.configure(border_color=LINE_2))
    return button


def badge(master: tk.Misc, text: str, red: bool = False) -> ctk.CTkFrame:
    """Mała pigułka mono: czerwona (zastępstwo) albo szara (np. odwołane)."""
    pill = ctk.CTkFrame(
        master, corner_radius=11, border_width=1,
        fg_color=RED_SOFT if red else PANEL_2, border_color=RED_LINE if red else LINE_2,
    )
    ctk.CTkLabel(
        pill, text=text.upper(), height=20, font=font(10, bold=True, mono=True), text_color=RED if red else MUTED
    ).pack(padx=10, pady=1)
    return pill


class Segmented(ctk.CTkFrame):
    """Pigułka z opcjami (jak przełącznik systemu na stronie): wybrana opcja jest biała z czarnym tekstem.

    Ma get()/set() jak CTkSegmentedButton, więc reszta kodu się nie zmienia.
    """

    def __init__(self, master: tk.Misc, values: list[str], height: int = 36,
                 command: Callable[[str], None] | None = None) -> None:
        super().__init__(
            master, height=height, corner_radius=height // 2, border_width=1, fg_color=PANEL_2, border_color=LINE_2
        )
        inner = height - 8
        self._value = ""
        self._command = command  # wołane po kliknięciu opcji (nie przy set() z kodu)
        self._font, self._font_bold = font(12), font(12, bold=True)
        self._buttons: dict[str, ctk.CTkButton] = {}
        for i, value in enumerate(values):
            button = ctk.CTkButton(
                self, text=value, width=20, height=inner, corner_radius=inner // 2, border_width=0,
                font=self._font, command=lambda v=value: self._clicked(v),
            )
            left = 4 if i == 0 else 1
            right = 4 if i == len(values) - 1 else 1
            button.grid(row=0, column=i, sticky="ew", padx=(left, right), pady=4)
            self.grid_columnconfigure(i, weight=1, uniform="segment")
            self._buttons[value] = button
        self._restyle()

    def get(self) -> str:
        return self._value

    def set(self, value: str) -> None:
        self._value = value
        self._restyle()

    def _clicked(self, value: str) -> None:
        self.set(value)
        if self._command:
            self._command(value)

    def _restyle(self) -> None:
        for value, button in self._buttons.items():
            if value == self._value:
                button.configure(fg_color=TEXT, hover_color=TEXT, text_color=ON_RED, font=self._font_bold)
            else:
                button.configure(fg_color=PANEL_2, hover_color=LINE, text_color=MUTED, font=self._font)


class StartButton(ctk.CTkButton):
    """Start/Stop automatycznego sprawdzania. Zachowuje się jak CTkSwitch: get()/select()/deselect()."""

    def __init__(self, master: tk.Misc, command: Callable[[], None]) -> None:
        self._running = False
        self._on_toggle = command
        super().__init__(
            master, height=42, corner_radius=21, border_width=1, font=font(14, bold=True), command=self._clicked
        )
        self._restyle()

    def _clicked(self) -> None:
        self._running = not self._running
        self._restyle()
        self._on_toggle()

    def get(self) -> int:
        return int(self._running)

    def select(self) -> None:
        self._running = True
        self._restyle()

    def deselect(self) -> None:
        self._running = False
        self._restyle()

    def _restyle(self) -> None:
        if self._running:  # działa -> miękka czerwień (jak „Try it” na stronie)
            self.configure(
                text=t("stop"), fg_color=RED_SOFT, hover_color=RED_SOFT_HOVER, border_color=RED_LINE, text_color=RED
            )
        else:
            self.configure(text=t("start"), fg_color=RED, hover_color=RED_HOVER, border_color=RED, text_color=ON_RED)

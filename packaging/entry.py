"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

from zastepstwa.__main__ import main

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma wszystkie moduły
    import tkinter

    import bs4  # noqa: F401
    import customtkinter  # noqa: F401  (wczytuje motywy z plików danych)
    import keyring

    import zastepstwa.app  # noqa: F401
    import zastepstwa.checker  # noqa: F401
    import zastepstwa.updates  # noqa: F401
    import certifi

    from zastepstwa import fonts, ui

    backend = keyring.get_keyring()
    font_files = list(fonts.FONT_DIR.glob("*.ttf"))
    icons_ok = (ui.ASSETS / "icon-32.png").exists() and (ui.ASSETS / "icon.ico").exists()
    print("Tcl/Tk", tkinter.Tcl().eval("info patchlevel"), "| keyring:", type(backend).__name__,
          "| czcionki:", len(font_files), "zarejestrowane:", fonts.load_fonts(), "| ikony:", icons_ok)
    sys.exit(1 if "fail" in type(backend).__module__ or len(font_files) < 4 or not icons_ok
             or not os.path.exists(certifi.where()) else 0)

main()

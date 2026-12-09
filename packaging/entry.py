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

    backend = keyring.get_keyring()
    print("Tcl/Tk", tkinter.Tcl().eval("info patchlevel"), "| keyring:", type(backend).__name__)
    sys.exit(1 if "fail" in type(backend).__module__ else 0)

main()

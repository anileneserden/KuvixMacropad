from __future__ import annotations

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMainWindow, QMessageBox

APP_NAME = "KuvixMacroPadStudio"
APP_VERSION = "0.1.1"
REPO_URL = "https://github.com/anileneserden/KuvixMacropad"


def show_about_dialog(parent: QMainWindow | None, platform_label: str = "") -> None:
    platform_line = f"\nPlatform: {platform_label}" if platform_label else ""
    text = (
        f"{APP_NAME} v{APP_VERSION}{platform_line}\n\n"
        "Kuvix Macropad için masaüstü yapılandırma ve makro stüdyosu.\n"
        f"Depo / Sürümler: {REPO_URL}"
    )
    QMessageBox.about(parent, f"{APP_NAME} — Hakkında", text)


def attach_help_menu(window: QMainWindow, platform_label: str = "") -> None:
    menu_bar = window.menuBar()
    help_menu = menu_bar.addMenu("Yardım")

    about_action = QAction("Hakkında", window)
    about_action.triggered.connect(lambda: show_about_dialog(window, platform_label))
    help_menu.addAction(about_action)
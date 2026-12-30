import json
import os
import sys
import threading
import time
from pathlib import Path

import serial
import serial.tools.list_ports
from pynput.keyboard import Controller, Key
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from common_ui import APP_VERSION, attach_help_menu

BASE_DIR = Path(__file__).resolve().parent


def get_data_dir() -> Path:
    if getattr(sys, "frozen", False):
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) / "KuvixMacroPad" if appdata else Path(sys.executable).resolve().parent
        base.mkdir(parents=True, exist_ok=True)
        return base
    return BASE_DIR


DATA_DIR = get_data_dir()
CONFIG_PATH = DATA_DIR / "keymap.json"
MACROS_DIR = DATA_DIR / "macros"


def resource_path(rel_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", BASE_DIR))
    return base / rel_path


KUVIX_QSS = """
QMainWindow, QDialog {
    background-color: #0d1117;
    color: #e6edf3;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}

QLabel {
    color: #ffffff;
}

QFrame#Card, QFrame#HeaderCard {
    background-color: #161b22;
    border: 1px solid #262f3b;
    border-radius: 10px;
}

QFrame#ButtonCard {
    background-color: #131820;
    border: 1px solid #232c38;
    border-radius: 8px;
}

QFrame#ButtonCard[active="true"] {
    background-color: #12261e;
    border: 1px solid #2ea043;
}

QLabel#BrandTitle {
    font-size: 18px;
    font-weight: 700;
    color: #f0f6fc;
}

QLabel#BrandSub {
    font-size: 11px;
    color: #8b949e;
}

QLabel#BtnBadge {
    background-color: #1f2937;
    color: #79c0ff;
    border: 1px solid #303d4d;
    border-radius: 6px;
    padding: 4px 8px;
    font-weight: 700;
    font-size: 11px;
}

QLabel#PinLabel {
    color: #8b949e;
    font-size: 12px;
    min-width: 58px;
}

QLabel#StatusIdle {
    color: #8b949e;
    background-color: #1c222b;
    border: 1px solid #2d3642;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
    min-width: 66px;
}

QLabel#StatusActive {
    color: #56d364;
    background-color: #11291a;
    border: 1px solid #2ea043;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    min-width: 66px;
}

QLabel#ConnBadgeOff {
    color: #f85149;
    background-color: #2c1618;
    border: 1px solid #6e2729;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#ConnBadgeOn {
    color: #56d364;
    background-color: #11291a;
    border: 1px solid #2ea043;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#FileLabel {
    color: #9da7b3;
    background-color: #0d1117;
    border: 1px dashed #30363d;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
}

QComboBox, QLineEdit, QSpinBox {
    background-color: #0d1117;
    color: #ffffff;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 9px;
    selection-background-color: #1f6feb;
}

QComboBox:focus, QLineEdit:focus, QSpinBox:focus {
    border: 1px solid #58a6ff;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 26px;
    border-left: 1px solid #30363d;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    background-color: #161b22;
}

QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #8b949e;
}

QComboBox QAbstractItemView {
    background-color: #161b22;
    color: #ffffff;
    border: 1px solid #363d47;
    selection-background-color: #1f6feb;
    selection-color: #ffffff;
    outline: none;
}

QComboBox QAbstractItemView::item {
    background-color: #161b22;
    color: #ffffff;
    padding: 6px 10px;
    min-height: 24px;
}

QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected {
    background-color: #1f6feb;
    color: #ffffff;
}

QPushButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #363d47;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #2d333b;
    border-color: #58a6ff;
}

QPushButton:pressed {
    background-color: #161b22;
}

QPushButton#PrimaryBtn {
    background-color: #1f6feb;
    border: 1px solid #388bfd;
    color: #ffffff;
}

QPushButton#PrimaryBtn:hover {
    background-color: #388bfd;
}

QPushButton#DangerBtn {
    background-color: #8e2428;
    border: 1px solid #f85149;
    color: #ffffff;
}

QPushButton#DangerBtn:hover {
    background-color: #a42b30;
}

QCheckBox {
    spacing: 7px;
    color: #ffffff;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #3b434d;
    background-color: #0d1117;
}

QCheckBox::indicator:checked {
    background-color: #2f81f7;
    border-color: #58a6ff;
}

QListWidget, QTextEdit {
    background-color: #0a0e14;
    color: #c9d1d9;
    border: 1px solid #262f3b;
    border-radius: 8px;
    padding: 6px;
    font-family: "Cascadia Code", "Consolas", monospace;
    font-size: 12px;
}

QMenuBar {
    background-color: #161b22;
    color: #e6edf3;
    border-bottom: 1px solid #262f3b;
}

QMenuBar::item:selected {
    background-color: #21262d;
}

QMenu {
    background-color: #161b22;
    color: #e6edf3;
    border: 1px solid #30363d;
}

QMenu::item:selected {
    background-color: #1f6feb;
}
"""

SPECIAL_KEYS = {
    "space": Key.space,
    "enter": Key.enter,
    "return": Key.enter,
    "esc": Key.esc,
    "tab": Key.tab,
    "backspace": Key.backspace,
    "shift": Key.shift,
    "ctrl": Key.ctrl,
    "alt": Key.alt,
    "win": Key.cmd,
    "super": Key.cmd,
    "f1": Key.f1,
    "f2": Key.f2,
    "f3": Key.f3,
    "f4": Key.f4,
    "f5": Key.f5,
    "f6": Key.f6,
    "f7": Key.f7,
    "f8": Key.f8,
    "f9": Key.f9,
    "f10": Key.f10,
    "f11": Key.f11,
    "f12": Key.f12,
}

KEY_CHOICES = (
    [str(i) for i in range(1, 10)]
    + ["0"]
    + [chr(c) for c in range(ord("a"), ord("z") + 1)]
    + [
        "space",
        "enter",
        "esc",
        "tab",
        "backspace",
        "shift",
        "ctrl",
        "alt",
        "win",
        "f1",
        "f2",
        "f3",
        "f4",
        "f5",
        "f6",
        "f7",
        "f8",
        "f9",
        "f10",
        "f11",
        "f12",
    ]
)


def parse_key(text: str):
    cleaned = text.strip().lower()
    if not cleaned:
        return None
    if cleaned in SPECIAL_KEYS:
        return SPECIAL_KEYS[cleaned]
    if len(cleaned) == 1:
        return cleaned
    return None


def parse_serial_line(line: str):
    if ":" not in line:
        return None
    left, right = [p.strip() for p in line.split(":", 1)]
    valid_ids = {"1", "2", "3", "4", "5", "6"}

    if left in ("DOWN", "UP") and right in valid_ids:
        return left, right
    if left.upper().startswith("BTN") and right in ("DOWN", "UP"):
        btn_id = left[3:].strip()
        if btn_id in valid_ids:
            return right, btn_id
    return None


def step_to_label(step: dict) -> str:
    if "press" in step:
        return f"PRESS: {step['press']}"
    if "release" in step:
        return f"RELEASE: {step['release']}"
    if "key" in step:
        return f"KEY: {step['key']}"
    if "timeout" in step:
        return f"TIMEOUT: {step['timeout']} ms"
    if "sleep" in step:
        return f"TIMEOUT: {step['sleep']} ms"
    if "text" in step:
        return f"TEXT: {step['text']}"
    return f"UNKNOWN: {step}"


class MacroEditorDialog(QDialog):
    def __init__(self, btn_id: str, steps: list, file_path: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Kuvix Makro Düzenleyici • Buton {btn_id}")
        self.resize(560, 440)
        self.steps = [dict(s) for s in steps if isinstance(s, dict)]
        self.file_path = file_path

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        header = QLabel(f"Buton {btn_id} Adım Dizisi")
        header.setObjectName("BrandTitle")
        layout.addWidget(header)

        add_card = QFrame()
        add_card.setObjectName("Card")
        add_row = QHBoxLayout(add_card)
        add_row.setContentsMargins(10, 10, 10, 10)

        self.step_type_combo = QComboBox()
        self.step_type_combo.addItems(["Key Press", "Key Release", "Key (Tap)", "Timeout (ms)", "Text"])

        self.step_key_combo = QComboBox()
        self.step_key_combo.setEditable(True)
        self.step_key_combo.addItems(KEY_CHOICES)
        self.step_key_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)

        self.step_value_edit = QLineEdit()
        self.step_value_edit.setPlaceholderText("ör. Deneme")
        self.step_value_edit.hide()

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 600000)
        self.timeout_spin.setValue(1000)
        self.timeout_spin.setSuffix(" ms")
        self.timeout_spin.hide()

        self.add_btn = QPushButton("Ekle")
        self.add_btn.setObjectName("PrimaryBtn")
        add_row.addWidget(self.step_type_combo)
        add_row.addWidget(self.step_key_combo, 1)
        add_row.addWidget(self.step_value_edit, 1)
        add_row.addWidget(self.timeout_spin, 1)
        add_row.addWidget(self.add_btn)
        layout.addWidget(add_card)

        self.step_list = QListWidget()
        layout.addWidget(self.step_list, 1)

        list_row = QHBoxLayout()
        self.up_btn = QPushButton("Yukarı")
        self.down_btn = QPushButton("Aşağı")
        self.remove_btn = QPushButton("Sil")
        self.clear_btn = QPushButton("Temizle")
        list_row.addWidget(self.up_btn)
        list_row.addWidget(self.down_btn)
        list_row.addWidget(self.remove_btn)
        list_row.addWidget(self.clear_btn)
        layout.addLayout(list_row)

        bottom_row = QHBoxLayout()
        self.save_file_btn = QPushButton("JSON Olarak Kaydet...")
        self.ok_btn = QPushButton("Tamam")
        self.ok_btn.setObjectName("PrimaryBtn")
        self.cancel_btn = QPushButton("İptal")
        bottom_row.addWidget(self.save_file_btn)
        bottom_row.addStretch(1)
        bottom_row.addWidget(self.ok_btn)
        bottom_row.addWidget(self.cancel_btn)
        layout.addLayout(bottom_row)

        self.step_type_combo.currentTextChanged.connect(self._on_type_changed)
        self.add_btn.clicked.connect(self._add_step)
        self.up_btn.clicked.connect(self._move_up)
        self.down_btn.clicked.connect(self._move_down)
        self.remove_btn.clicked.connect(self._remove_step)
        self.clear_btn.clicked.connect(self._clear_steps)
        self.save_file_btn.clicked.connect(self._save_to_file)
        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)

        self._refresh_list()

    def _on_type_changed(self, text: str):
        is_timeout = text.startswith("Timeout")
        is_key = text.startswith("Key")
        self.timeout_spin.setVisible(is_timeout)
        self.step_key_combo.setVisible(is_key)
        self.step_value_edit.setVisible(not is_timeout and not is_key)

    def _refresh_list(self):
        self.step_list.clear()
        for step in self.steps:
            self.step_list.addItem(step_to_label(step))

    def _add_step(self):
        kind = self.step_type_combo.currentText()
        if kind.startswith("Timeout"):
            self.steps.append({"timeout": int(self.timeout_spin.value())})
        elif kind == "Key Press":
            val = self.step_key_combo.currentText().strip()
            if val:
                self.steps.append({"press": val})
                self.step_key_combo.setCurrentIndex(0)
        elif kind == "Key Release":
            val = self.step_key_combo.currentText().strip()
            if val:
                self.steps.append({"release": val})
                self.step_key_combo.setCurrentIndex(0)
        elif kind == "Key (Tap)":
            val = self.step_key_combo.currentText().strip()
            if val:
                self.steps.append({"key": val})
                self.step_key_combo.setCurrentIndex(0)
        else:
            val = self.step_value_edit.text()
            if val:
                self.steps.append({"text": val})
                self.step_value_edit.clear()
        self._refresh_list()

    def _move_up(self):
        row = self.step_list.currentRow()
        if row > 0:
            self.steps[row - 1], self.steps[row] = self.steps[row], self.steps[row - 1]
            self._refresh_list()
            self.step_list.setCurrentRow(row - 1)

    def _move_down(self):
        row = self.step_list.currentRow()
        if 0 <= row < len(self.steps) - 1:
            self.steps[row + 1], self.steps[row] = self.steps[row], self.steps[row + 1]
            self._refresh_list()
            self.step_list.setCurrentRow(row + 1)

    def _remove_step(self):
        row = self.step_list.currentRow()
        if row >= 0:
            self.steps.pop(row)
            self._refresh_list()

    def _clear_steps(self):
        self.steps.clear()
        self._refresh_list()

    def _save_to_file(self):
        MACROS_DIR.mkdir(parents=True, exist_ok=True)
        start_path = self.file_path or str(MACROS_DIR / "macro.json")
        path, _ = QFileDialog.getSaveFileName(
            self, "Makro Dosyasını Kaydet", start_path, "JSON Dosyaları (*.json)"
        )
        if not path:
            return
        Path(path).write_text(
            json.dumps({"steps": self.steps}, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        self.file_path = path
        QMessageBox.information(self, "Kaydedildi", f"Makro kaydedildi:\n{path}")


class SerialReaderThread(QThread):
    event_received = pyqtSignal(str, str)
    log_message = pyqtSignal(str)
    disconnected = pyqtSignal()

    def __init__(self, port: str, baud: int = 115200):
        super().__init__()
        self.port = port
        self.baud = baud
        self._running = True
        self._ser = None

    def run(self):
        try:
            self._ser = serial.Serial(self.port, self.baud, timeout=0.2)
            self.log_message.emit(f"Bağlandı: {self.port} @ {self.baud}")
        except Exception as exc:
            self.log_message.emit(f"Bağlantı hatası: {exc}")
            self.disconnected.emit()
            return

        while self._running:
            try:
                raw = self._ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                self.log_message.emit(f"[RAW] {line}")
                parsed = parse_serial_line(line)
                if parsed is not None:
                    action, btn_id = parsed
                    self.event_received.emit(action, btn_id)
            except Exception as exc:
                self.log_message.emit(f"Okuma hatası: {exc}")
                break

        if self._ser and self._ser.is_open:
            try:
                self._ser.close()
            except Exception:
                pass
        self.disconnected.emit()

    def stop(self):
        self._running = False


class ButtonRowWidgets:
    def __init__(self, btn_id: str, pin: int):
        self.btn_id = btn_id
        self.card = QFrame()
        self.card.setObjectName("ButtonCard")
        self.card.setProperty("active", False)

        layout = QHBoxLayout(self.card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        self.badge = QLabel(f"BTN {btn_id}")
        self.badge.setObjectName("BtnBadge")

        self.pin_label = QLabel(f"Pin {pin}")
        self.pin_label.setObjectName("PinLabel")

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Key", "Text", "Macro"])
        self.type_combo.setMinimumWidth(92)

        self.key_combo = QComboBox()
        self.key_combo.setEditable(True)
        self.key_combo.addItems(KEY_CHOICES)
        self.key_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)

        self.value_edit = QLineEdit()
        self.value_edit.setPlaceholderText("Basınca yazılacak metin...")
        self.value_edit.hide()

        self.macro_container = QWidget()
        macro_layout = QHBoxLayout(self.macro_container)
        macro_layout.setContentsMargins(0, 0, 0, 0)
        macro_layout.setSpacing(6)
        self.file_label = QLabel("Dosya seçilmedi")
        self.file_label.setObjectName("FileLabel")
        self.select_file_btn = QPushButton("Select File")
        self.configure_btn = QPushButton("Ayarla")
        macro_layout.addWidget(self.file_label, 1)
        macro_layout.addWidget(self.select_file_btn)
        macro_layout.addWidget(self.configure_btn)
        self.macro_container.hide()

        self.status_label = QLabel("BOŞTA")
        self.status_label.setObjectName("StatusIdle")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.value_stack = QStackedWidget()
        self.value_stack.addWidget(self.key_combo)
        self.value_stack.addWidget(self.value_edit)
        self.value_stack.addWidget(self.macro_container)

        layout.addWidget(self.badge)
        layout.addWidget(self.pin_label)
        layout.addWidget(self.type_combo)
        layout.addWidget(self.value_stack, 1)
        layout.addWidget(self.status_label)

        self.macro_steps = []
        self.macro_file = ""

    def set_key_value(self, val: str):
        cleaned = val.strip()
        if not cleaned:
            self.key_combo.setCurrentIndex(0)
            return
        idx = self.key_combo.findText(cleaned, Qt.MatchFlag.MatchFixedString)
        if idx < 0:
            self.key_combo.addItem(cleaned)
            idx = self.key_combo.findText(cleaned, Qt.MatchFlag.MatchFixedString)
        self.key_combo.setCurrentIndex(idx)

    def get_key_value(self) -> str:
        return self.key_combo.currentText().strip()

    def set_pressed(self, pressed: bool):
        self.card.setProperty("active", pressed)
        self.status_label.setText("BASILI" if pressed else "BOŞTA")
        self.status_label.setObjectName("StatusActive" if pressed else "StatusIdle")
        for w in (self.card, self.status_label):
            w.style().unpolish(w)
            w.style().polish(w)


class KuvixMacroPadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kuvix MacroPad Studio")
        self.resize(840, 680)

        self.keyboard = Controller()
        self.reader_thread = None
        self.active_pressed = {}
        self.rows = {}
        self._force_quit = False
        self._tray_notified = False

        self._build_ui()
        attach_help_menu(self, platform_label="Windows x64")
        self._load_config()
        self._refresh_ports()
        self._init_tray()

    def _resolve_icon_path(self) -> Path | None:
        candidates = (
            resource_path("icon.png"),
            Path(__file__).resolve().parent.parent / "assets" / "icon.png",
        )
        for p in candidates:
            if p.exists():
                return p
        return None

    def _init_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        icon_path = self._resolve_icon_path()
        icon = QIcon(str(icon_path)) if icon_path else self.windowIcon()

        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("Kuvix MacroPad Studio")

        menu = QMenu(self)
        show_action = QAction("Göster", self)
        quit_action = QAction("Çıkış", self)

        show_action.triggered.connect(self._show_from_tray)
        quit_action.triggered.connect(self._quit_app)

        menu.addAction(show_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _show_from_tray(self):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self._show_from_tray()

    def _quit_app(self):
        self._force_quit = True
        if hasattr(self, "tray"):
            self.tray.hide()
        self.close()
        app = QApplication.instance()
        if app is not None:
            app.quit()

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        header_card = QFrame()
        header_card.setObjectName("HeaderCard")
        header_layout = QVBoxLayout(header_card)
        header_layout.setContentsMargins(14, 12, 14, 12)
        header_layout.setSpacing(10)

        title_row = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_lbl = QLabel("Kuvix MacroPad Studio")
        title_lbl.setObjectName("BrandTitle")
        sub_lbl = QLabel("Kuvix Hardware Serial Remapper • Windows Makro Motoru")
        sub_lbl.setObjectName("BrandSub")
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        self.conn_badge = QLabel("AYRIK")
        self.conn_badge.setObjectName("ConnBadgeOff")

        title_row.addLayout(title_col)
        title_row.addStretch(1)
        title_row.addWidget(self.conn_badge)
        header_layout.addLayout(title_row)

        port_row = QHBoxLayout()
        self.port_combo = QComboBox()
        self.refresh_btn = QPushButton("Yenile")
        self.connect_btn = QPushButton("Bağlan")
        self.connect_btn.setObjectName("PrimaryBtn")
        self.remap_enabled_cb = QCheckBox("Tuş Enjeksiyonu Aktif")
        self.remap_enabled_cb.setChecked(True)

        port_row.addWidget(QLabel("Port:"))
        port_row.addWidget(self.port_combo, 1)
        port_row.addWidget(self.refresh_btn)
        port_row.addWidget(self.connect_btn)
        port_row.addWidget(self.remap_enabled_cb)
        header_layout.addLayout(port_row)

        layout.addWidget(header_card)

        buttons_card = QFrame()
        buttons_card.setObjectName("Card")
        grid = QGridLayout(buttons_card)
        grid.setContentsMargins(12, 12, 12, 12)
        grid.setVerticalSpacing(8)

        pin_map = {"1": 2, "2": 3, "3": 4, "4": 5, "5": 6, "6": 7}
        defaults = {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "6": "6"}

        for row_idx in range(6):
            btn_id = str(row_idx + 1)
            row = ButtonRowWidgets(btn_id, pin_map[btn_id])
            row.set_key_value(defaults[btn_id])
            self.rows[btn_id] = row

            grid.addWidget(row.card, row_idx, 0)

            row.type_combo.currentTextChanged.connect(
                lambda mode, b=btn_id: self._on_row_type_changed(b, mode)
            )
            row.select_file_btn.clicked.connect(
                lambda _, b=btn_id: self._select_macro_file(b)
            )
            row.configure_btn.clicked.connect(
                lambda _, b=btn_id: self._open_macro_editor(b)
            )

        layout.addWidget(buttons_card)

        action_row = QHBoxLayout()
        self.save_btn = QPushButton("Eşlemeleri Kaydet")
        self.save_btn.setObjectName("PrimaryBtn")
        self.clear_log_btn = QPushButton("Logu Temizle")
        self.platform_lbl = QLabel("Windows Backend: HAZIR (pynput)")
        self.platform_lbl.setObjectName("BrandSub")

        action_row.addWidget(self.save_btn)
        action_row.addWidget(self.clear_log_btn)
        action_row.addStretch(1)
        action_row.addWidget(self.platform_lbl)
        layout.addLayout(action_row)

        log_card = QFrame()
        log_card.setObjectName("Card")
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(10, 10, 10, 10)
        log_layout.setSpacing(6)
        log_title = QLabel("Seri & Enjeksiyon Günlüğü")
        log_title.setObjectName("BrandSub")
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        log_layout.addWidget(log_title)
        log_layout.addWidget(self.log_box, 1)
        layout.addWidget(log_card, 1)

        self.setCentralWidget(root)

        self.refresh_btn.clicked.connect(self._refresh_ports)
        self.connect_btn.clicked.connect(self._toggle_connection)
        self.save_btn.clicked.connect(self._save_config)
        self.clear_log_btn.clicked.connect(self.log_box.clear)

    def _set_connected_ui(self, connected: bool):
        self.conn_badge.setText("BAĞLI" if connected else "AYRIK")
        self.conn_badge.setObjectName("ConnBadgeOn" if connected else "ConnBadgeOff")
        self.conn_badge.style().unpolish(self.conn_badge)
        self.conn_badge.style().polish(self.conn_badge)

        self.connect_btn.setText("Kes" if connected else "Bağlan")
        self.connect_btn.setObjectName("DangerBtn" if connected else "PrimaryBtn")
        self.connect_btn.style().unpolish(self.connect_btn)
        self.connect_btn.style().polish(self.connect_btn)

    def _on_row_type_changed(self, btn_id: str, mode: str):
        row = self.rows[btn_id]
        index_map = {"Key": 0, "Text": 1, "Macro": 2}
        row.value_stack.setCurrentIndex(index_map.get(mode, 0))

    def _select_macro_file(self, btn_id: str):
        row = self.rows[btn_id]
        MACROS_DIR.mkdir(parents=True, exist_ok=True)
        path, _ = QFileDialog.getOpenFileName(
            self,
            f"Buton {btn_id} Makro Dosyası Seç",
            row.macro_file or str(MACROS_DIR),
            "JSON (*.json)",
        )
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            steps = data.get("steps", data if isinstance(data, list) else [])
            if not isinstance(steps, list):
                raise ValueError("Geçersiz makro formatı")
            row.macro_file = path
            row.macro_steps = steps
            row.file_label.setText(Path(path).name)
        except Exception as exc:
            QMessageBox.warning(self, "Hata", f"Makro dosyası okunamadı:\n{exc}")

    def _open_macro_editor(self, btn_id: str):
        row = self.rows[btn_id]
        dlg = MacroEditorDialog(btn_id, row.macro_steps, row.macro_file, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            row.macro_steps = dlg.steps
            row.macro_file = dlg.file_path
            row.file_label.setText(
                Path(dlg.file_path).name if dlg.file_path else f"{len(row.macro_steps)} adım"
            )

    def _log(self, msg: str):
        self.log_box.append(msg)

    def _refresh_ports(self):
        self.port_combo.clear()
        for p in serial.tools.list_ports.comports():
            self.port_combo.addItem(f"{p.device} ({p.description})", p.device)

    def _toggle_connection(self):
        if self.reader_thread and self.reader_thread.isRunning():
            self.reader_thread.stop()
            self.reader_thread.wait(1000)
            return

        port = self.port_combo.currentData()
        if not port:
            self._log("Seçili seri port yok.")
            return

        self.connect_btn.setEnabled(False)
        self.reader_thread = SerialReaderThread(port, 115200)
        self.reader_thread.event_received.connect(self._handle_button_event)
        self.reader_thread.log_message.connect(self._log)
        self.reader_thread.disconnected.connect(self._on_disconnected)
        self.reader_thread.start()
        self._set_connected_ui(True)
        self.connect_btn.setEnabled(True)

    def _on_disconnected(self):
        self._release_all_keys()
        self._set_connected_ui(False)
        self.connect_btn.setEnabled(True)

    def _press_combo(self, combo_text: str):
        parts = [p.strip().lower() for p in combo_text.split("+") if p.strip()]
        if not parts:
            return
        parsed = [parse_key(p) for p in parts]
        if any(k is None for k in parsed):
            return
        for k in parsed:
            self.keyboard.press(k)
            time.sleep(0.015)
        time.sleep(0.04)
        for k in reversed(parsed):
            self.keyboard.release(k)
            time.sleep(0.01)

    def _release_all_keys(self):
        for btn_id, key_obj in list(self.active_pressed.items()):
            try:
                self.keyboard.release(key_obj)
            except Exception:
                pass
            del self.active_pressed[btn_id]
            self.rows[btn_id].set_pressed(False)

    def _paste_text(self, text: str):
        text = text.strip()
        if not text:
            self._log("Text boş, atlandı.")
            return

        app = QApplication.instance()
        if app is not None:
            app.clipboard().setText(text)
            time.sleep(0.02)

        try:
            self.keyboard.press(Key.ctrl)
            self.keyboard.press("v")
            time.sleep(0.03)
            self.keyboard.release("v")
            self.keyboard.release(Key.ctrl)
            self._log("Text -> Ctrl+V ile yapıştırıldı")
        except Exception as exc:
            self._log(f"Ctrl+V hatası, doğrudan yazım deneniyor: {exc}")
            try:
                self.keyboard.type(text)
            except Exception as type_exc:
                self._log(f"pynput yazım hatası: {type_exc}")

    def _run_sequence(self, steps: list):
        held_keys = []
        try:
            for step in steps:
                if not isinstance(step, dict):
                    continue
                if "timeout" in step:
                    time.sleep(max(0, int(step["timeout"])) / 1000.0)
                elif "sleep" in step:
                    time.sleep(max(0, int(step["sleep"])) / 1000.0)
                elif "press" in step:
                    k = parse_key(str(step["press"]))
                    if k is not None:
                        self.keyboard.press(k)
                        held_keys.append(k)
                elif "release" in step:
                    k = parse_key(str(step["release"]))
                    if k is not None:
                        self.keyboard.release(k)
                        held_keys = [x for x in held_keys if x != k]
                elif "key" in step:
                    key_text = str(step["key"]).strip()
                    if "+" in key_text:
                        self._press_combo(key_text)
                        continue
                    k = parse_key(key_text)
                    if k is not None:
                        self.keyboard.press(k)
                        time.sleep(0.03)
                        self.keyboard.release(k)
                elif "text" in step:
                    self._paste_text(str(step["text"]))
        finally:
            for k in reversed(held_keys):
                try:
                    self.keyboard.release(k)
                except Exception:
                    pass

    def _handle_button_event(self, action: str, btn_id: str):
        row = self.rows[btn_id]
        mode = row.type_combo.currentText()

        if action == "DOWN":
            row.set_pressed(True)
            self._log(f"BTN {btn_id} DOWN [{mode}]")
            if not self.remap_enabled_cb.isChecked():
                return
            try:
                if mode == "Text":
                    self._paste_text(row.value_edit.text())
                elif mode == "Key":
                    key_text = row.get_key_value()
                    if "+" in key_text:
                        self._press_combo(key_text)
                        return
                    k = parse_key(key_text)
                    if k is not None:
                        self.keyboard.press(k)
                        self.active_pressed[btn_id] = k
                elif mode == "Macro":
                    steps = row.macro_steps
                    if row.macro_file and Path(row.macro_file).exists():
                        data = json.loads(Path(row.macro_file).read_text(encoding="utf-8"))
                        steps = data.get("steps", data if isinstance(data, list) else steps)
                    if steps:
                        threading.Thread(
                            target=self._run_sequence, args=(steps,), daemon=True
                        ).start()
            except Exception as exc:
                self._log(f"Enjeksiyon hatası: {exc}")
        elif action == "UP":
            row.set_pressed(False)
            self._log(f"BTN {btn_id} UP")
            key_obj = self.active_pressed.pop(btn_id, None)
            if key_obj is not None:
                try:
                    self.keyboard.release(key_obj)
                except Exception:
                    pass

    def _save_config(self):
        data = {}
        for btn_id, row in self.rows.items():
            mode = row.type_combo.currentText()
            if mode == "Macro":
                data[btn_id] = {
                    "type": "macro",
                    "file": row.macro_file,
                    "steps": row.macro_steps,
                }
            elif mode == "Text":
                data[btn_id] = {"type": "text", "value": row.value_edit.text()}
            else:
                data[btn_id] = {"type": "key", "value": row.get_key_value()}
        CONFIG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        self._log(f"Kaydedildi: {CONFIG_PATH}")

    def _load_config(self):
        if not CONFIG_PATH.exists():
            return
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            for btn_id, cfg in data.items():
                if btn_id not in self.rows:
                    continue
                row = self.rows[btn_id]
                if isinstance(cfg, str):
                    cfg = {"type": "key", "value": cfg}
                kind = cfg.get("type", "key")
                if kind == "macro":
                    row.type_combo.setCurrentText("Macro")
                    row.macro_file = str(cfg.get("file", ""))
                    row.macro_steps = cfg.get("steps", [])
                    row.file_label.setText(
                        Path(row.macro_file).name if row.macro_file else f"{len(row.macro_steps)} adım"
                    )
                elif kind == "text":
                    row.type_combo.setCurrentText("Text")
                    row.value_edit.setText(str(cfg.get("value", "")))
                else:
                    row.type_combo.setCurrentText("Key")
                    row.set_key_value(str(cfg.get("value", "")))
                self._on_row_type_changed(btn_id, row.type_combo.currentText())
        except Exception as exc:
            self._log(f"Konfigürasyon okunamadı: {exc}")

    def closeEvent(self, event):
        if not self._force_quit and hasattr(self, "tray") and self.tray.isVisible():
            event.ignore()
            self.hide()
            if not self._tray_notified:
                self.tray.showMessage(
                    "Kuvix MacroPad Studio",
                    "Uygulama sistem tepsisinde çalışmaya devam ediyor.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000,
                )
                self._tray_notified = True
            return

        if self.reader_thread and self.reader_thread.isRunning():
            self.reader_thread.stop()
            self.reader_thread.wait(1000)
        self._release_all_keys()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Kuvix MacroPad Studio")
    app.setQuitOnLastWindowClosed(False)
    icon_candidates = (
        resource_path("icon.png"),
        Path(__file__).resolve().parent.parent / "assets" / "icon.png",
    )
    icon_path = next((p for p in icon_candidates if p.exists()), None)
    if icon_path:
        app.setWindowIcon(QIcon(str(icon_path)))
    app.setStyleSheet(KUVIX_QSS)
    win = KuvixMacroPadWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
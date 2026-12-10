"""Shared cross-platform Qt theme, light palette protection, and dialogs."""
from __future__ import annotations

import sys

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPalette
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from i18n import DEFAULT_LANGUAGE, tr


def platform_font_family() -> str:
    """Return a crisp, native sans-serif stack for macOS, Windows, or Linux."""
    if sys.platform == "darwin":
        return '".AppleSystemUIFont", "SF Pro Text", "PingFang SC", "Helvetica Neue", sans-serif'
    if sys.platform == "win32":
        return '"Segoe UI", "Microsoft YaHei UI", "Microsoft YaHei", sans-serif'
    return '"Noto Sans", "DejaVu Sans", sans-serif'


def build_app_stylesheet() -> str:
    """Precision Metrology Light QSS tailored for Operate-mode engineering tools."""
    font_stack = platform_font_family()
    return f"""
QMainWindow, QDialog {{
    background-color: #f4f5f7;
    color: #111827;
    font-family: {font_stack};
    font-size: 9.5pt;
}}
QWidget {{
    font-family: {font_stack};
}}
QFrame#topHeaderBar {{
    background-color: #ffffff;
    border-bottom: 1px solid #d6dde6;
}}
QFrame#fileSourceBar {{
    background-color: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
}}
QFrame#chartCard, QFrame#tableCard {{
    background-color: #ffffff;
    border: 1px solid #d6dde6;
    border-radius: 8px;
}}
QFrame#chartToolbar {{
    background-color: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}}
QGroupBox {{
    background-color: #ffffff;
    border: 1px solid #d6dde6;
    border-radius: 8px;
    margin-top: 13px;
    padding: 13px 10px 10px 10px;
    font-weight: 700;
    color: #111827;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: #0f4c5c;
    background-color: #ffffff;
}}
QLabel {{
    color: #374151;
}}
QLabel#appTitleLabel {{
    font-size: 11.5pt;
    font-weight: 700;
    color: #111827;
}}
QLabel#versionBadge {{
    background-color: #e6f2f5;
    color: #0f4c5c;
    border: 1px solid #b8dbe3;
    border-radius: 8px;
    padding: 2px 8px;
    font-size: 8.5pt;
    font-weight: 700;
}}
QLabel#fileBadge {{
    background-color: #ffffff;
    border: 1px solid #d6dde6;
    border-radius: 5px;
    padding: 3px 8px;
    color: #475569;
    font-size: 8.5pt;
}}
QLabel#zoomBadge {{
    background-color: #eef2f6;
    border: 1px solid #d6dde6;
    color: #1f2937;
    border-radius: 5px;
    padding: 3px 8px;
    font-size: 8.5pt;
    font-weight: 600;
}}
QLabel#pageLabel {{
    font-weight: 700;
    color: #111827;
    padding: 0 5px;
}}
QLabel#sectionHeader {{
    font-size: 10pt;
    font-weight: 700;
    color: #111827;
}}
QLabel#subtleHint {{
    font-size: 8.5pt;
    color: #64748b;
}}
QPushButton {{
    background-color: #ffffff;
    color: #1f2937;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: #f8fafc;
    border-color: #94a3b8;
}}
QPushButton:pressed {{
    background-color: #e2e8f0;
}}
QPushButton:focus {{
    border: 1.5px solid #0f4c5c;
}}
QPushButton:checked {{
    background-color: #e6f2f5;
    border-color: #0f4c5c;
    color: #0f4c5c;
}}
QPushButton:disabled {{
    background-color: #f1f5f9;
    color: #94a3b8;
    border-color: #e2e8f0;
}}
QPushButton#primaryButton {{
    background-color: #0f4c5c;
    color: #ffffff;
    border: 1px solid #0b3a47;
    padding: 7px 14px;
    font-size: 10pt;
    font-weight: 700;
}}
QPushButton#primaryButton:hover {{
    background-color: #0b3a47;
}}
QPushButton#primaryButton:pressed {{
    background-color: #082b35;
}}
QPushButton#primaryButton:disabled {{
    background-color: #94a3b8;
    border-color: #94a3b8;
    color: #f8fafc;
}}
QPushButton#accentSecondary {{
    background-color: #eef6f8;
    color: #0f4c5c;
    border: 1px solid #b8dbe3;
}}
QPushButton#accentSecondary:hover {{
    background-color: #dceef3;
    border-color: #8bc3d1;
}}
QPushButton#modeButton {{
    background-color: #f0fdfa;
    color: #0f766e;
    border: 1px solid #99f6e4;
    font-weight: 700;
}}
QPushButton#modeButton:hover {{
    background-color: #ccfbf1;
}}
QPushButton#dangerSubtle {{
    color: #b91c1c;
    border-color: #fecaca;
    background-color: #fef2f2;
}}
QPushButton#dangerSubtle:hover {{
    background-color: #fee2e2;
}}
QPushButton#miniLinkButton {{
    background-color: transparent;
    border: none;
    color: #0f4c5c;
    padding: 2px 6px;
    font-size: 8.5pt;
    font-weight: 600;
}}
QPushButton#miniLinkButton:hover {{
    text-decoration: underline;
    background-color: #eef6f8;
    border-radius: 4px;
}}
QLineEdit, QComboBox, QSpinBox {{
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 8px;
    color: #111827;
    min-height: 22px;
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 1.5px solid #0f4c5c;
}}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled {{
    background-color: #f1f5f9;
    color: #94a3b8;
    border-color: #e2e8f0;
}}
QComboBox QAbstractItemView {{
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    selection-background-color: #e6f2f5;
    selection-color: #0f4c5c;
    outline: 0;
}}
QCheckBox, QRadioButton {{
    color: #1f2937;
    spacing: 6px;
}}
QCheckBox:disabled, QRadioButton:disabled {{
    color: #94a3b8;
}}
QListWidget, QTableWidget {{
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    alternate-background-color: #f8fafc;
    selection-background-color: #e6f2f5;
    selection-color: #0f4c5c;
    gridline-color: #e2e8f0;
    outline: 0;
}}
QHeaderView::section {{
    background-color: #f1f5f9;
    color: #374151;
    font-weight: 700;
    padding: 5px 7px;
    border: none;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #cbd5e1;
}}
QProgressBar {{
    background-color: #e2e8f0;
    border: none;
    border-radius: 4px;
    height: 8px;
}}
QProgressBar::chunk {{
    background-color: #0f4c5c;
    border-radius: 4px;
}}
QSlider::groove:horizontal {{
    height: 4px;
    background: #d6dde6;
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: #0f4c5c;
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: #ffffff;
    border: 1.5px solid #0f4c5c;
    width: 13px;
    height: 13px;
    margin: -5px 0;
    border-radius: 7px;
}}
QSlider::handle:horizontal:hover {{
    background: #e6f2f5;
}}
QSplitter::handle {{
    background-color: #e2e8f0;
}}
QSplitter::handle:horizontal {{
    width: 4px;
}}
QSplitter::handle:vertical {{
    height: 4px;
}}
QScrollArea {{
    border: none;
    background-color: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 9px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: #cbd5e1;
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: #94a3b8;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
    height: 0px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 9px;
    margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: #cbd5e1;
    border-radius: 4px;
    min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{
    background: #94a3b8;
}}
QToolTip {{
    background-color: #111827;
    color: #f8fafc;
    border: 1px solid #374151;
    border-radius: 4px;
    padding: 4px 8px;
}}
"""


APP_STYLESHEET = build_app_stylesheet()


def _build_light_palette() -> QPalette:
    """Explicit light palette so macOS/Windows Dark Mode never bleeds into light QSS."""
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor("#f4f5f7"))
    pal.setColor(QPalette.ColorRole.WindowText, QColor("#111827"))
    pal.setColor(QPalette.ColorRole.Base, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#f8fafc"))
    pal.setColor(QPalette.ColorRole.ToolTipBase, QColor("#111827"))
    pal.setColor(QPalette.ColorRole.ToolTipText, QColor("#f8fafc"))
    pal.setColor(QPalette.ColorRole.Text, QColor("#111827"))
    pal.setColor(QPalette.ColorRole.PlaceholderText, QColor("#64748b"))
    pal.setColor(QPalette.ColorRole.Button, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.ButtonText, QColor("#1f2937"))
    pal.setColor(QPalette.ColorRole.BrightText, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.Highlight, QColor("#0f4c5c"))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.Link, QColor("#0f4c5c"))
    pal.setColor(QPalette.ColorRole.Light, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.Midlight, QColor("#e2e8f0"))
    pal.setColor(QPalette.ColorRole.Mid, QColor("#94a3b8"))
    pal.setColor(QPalette.ColorRole.Dark, QColor("#64748b"))
    pal.setColor(QPalette.ColorRole.Shadow, QColor("#334155"))

    # Disabled group
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor("#94a3b8"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor("#94a3b8"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor("#94a3b8"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Base, QColor("#f1f5f9"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, QColor("#f1f5f9"))
    return pal


def apply_app_theme(app: QApplication | None = None) -> None:
    """Apply cross-platform Fusion style, immune light palette, font, and QSS once."""
    instance = app or QApplication.instance()
    if instance is None or not isinstance(instance, QApplication):
        return
    if instance.property("_auto_charting_themed"):
        return
    instance.setStyle("Fusion")
    instance.setPalette(_build_light_palette())
    base_font = QFont()
    if sys.platform == "darwin":
        base_font.setFamily(".AppleSystemUIFont")
        base_font.setPointSize(11)
    elif sys.platform == "win32":
        base_font.setFamily("Segoe UI")
        base_font.setPointSize(9)
    else:
        base_font.setPointSize(9)
    instance.setFont(base_font)
    instance.setStyleSheet(APP_STYLESHEET)
    instance.setProperty("_auto_charting_themed", True)


def fit_window_to_screen(window: QMainWindow, preferred_w: int = 1500, preferred_h: int = 920) -> None:
    """Size window cleanly within the active screen's available geometry (MacBook & Windows DPI safe)."""
    screen = QGuiApplication.primaryScreen()
    if screen is None:
        window.resize(preferred_w, preferred_h)
        return
    avail = screen.availableGeometry()
    w = min(preferred_w, max(960, int(avail.width() * 0.94)))
    h = min(preferred_h, max(620, int(avail.height() * 0.92)))
    window.resize(w, h)


def excel_column_label(index: int) -> str:
    """Convert 0-based column index to Excel letter (0 -> A, 25 -> Z, 26 -> AA)."""
    if index < 0:
        return "?"
    chars: list[str] = []
    n = index + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(65 + rem))
    return "".join(reversed(chars))


class TableZoomFilter(QObject):
    """Support macOS trackpad pinch and Ctrl/Cmd+Wheel font zoom on summary/fail tables."""

    def __init__(self, targets: dict[QObject, QTableWidget], parent=None):
        super().__init__(parent)
        self._targets = targets

    def eventFilter(self, watched, event):
        table = self._targets.get(watched)
        if table is None:
            return super().eventFilter(watched, event)
        if event.type() == QEvent.Type.NativeGesture and event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
            val = float(event.value())
            if val:
                factor = max(0.5, min(2.0, 1.0 + val))
                self._zoom_table(table, factor)
                return True
        zoom_mods = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier
        if event.type() == QEvent.Type.Wheel and (event.modifiers() & zoom_mods):
            steps = event.angleDelta().y() / 120.0
            if steps:
                self._zoom_table(table, 1.12 ** steps)
                return True
        return super().eventFilter(watched, event)

    @staticmethod
    def _zoom_table(table: QTableWidget, factor: float):
        font = table.font()
        size = font.pointSizeF() or 10.0
        font.setPointSizeF(max(7.0, min(24.0, size * factor)))
        table.setFont(font)
        table.horizontalHeader().setFont(font)
        table.verticalHeader().setFont(font)
        table.resizeRowsToContents()


class MultiSheetDialog(QDialog):
    def __init__(self, sheets: list[str], lang: str = DEFAULT_LANGUAGE, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("dlg_select_sheets_title", lang))
        self.resize(420, 340)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("dlg_select_sheets_hint", lang)))
        self.items = QListWidget()
        self.items.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.items.addItems(sheets)
        for i in range(self.items.count()):
            self.items.item(i).setSelected(i == 0)
        layout.addWidget(self.items)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected(self) -> list[str]:
        return [i.text() for i in self.items.selectedItems()]


class InsightHeaderDialog(QDialog):
    """Friendly header-row chooser showing a live preview of the first 12 rows."""

    def __init__(self, preview_rows: list[list[str]], suggested_row: int, lang: str = DEFAULT_LANGUAGE, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("dlg_insight_header_title", lang))
        self.resize(740, 420)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("dlg_insight_header_prompt", lang)))

        row_bar = QHBoxLayout()
        self.spin = QSpinBox()
        self.spin.setRange(1, 1_000_000)
        self.spin.setValue(max(1, int(suggested_row)))
        row_bar.addWidget(self.spin)
        row_bar.addStretch(1)
        layout.addLayout(row_bar)

        max_cols = max((len(r) for r in preview_rows), default=0)
        self.preview = QTableWidget(len(preview_rows), max_cols)
        self.preview.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.preview.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.preview.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.preview.setVerticalHeaderLabels([f"Row {i + 1}" for i in range(len(preview_rows))])
        self.preview.setHorizontalHeaderLabels([f"Col {excel_column_label(c)}" for c in range(max_cols)])
        for r_idx, row_vals in enumerate(preview_rows):
            for c_idx, val in enumerate(row_vals):
                self.preview.setItem(r_idx, c_idx, QTableWidgetItem(val))
        self.preview.resizeColumnsToContents()
        if 1 <= suggested_row <= len(preview_rows):
            self.preview.selectRow(suggested_row - 1)
        self.preview.cellClicked.connect(lambda r, _c: self.spin.setValue(r + 1))
        layout.addWidget(self.preview, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def header_row(self) -> int:
        return int(self.spin.value())


class ExportOptionsDialog(QDialog):
    def __init__(self, has_fail: bool, lang: str = DEFAULT_LANGUAGE, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("dlg_export_opts_title", lang))
        layout = QVBoxLayout(self)
        self.options: dict[str, QCheckBox] = {}
        for key, label_key, checked in [
            ("charts", "opt_charts", True),
            ("summary", "opt_summary", True),
            ("stats", "opt_stats", True),
            ("failures", "opt_failures", has_fail),
            ("data", "opt_data", True),
        ]:
            cb = QCheckBox(tr(label_key, lang))
            cb.setChecked(checked)
            self.options[key] = cb
            layout.addWidget(cb)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected(self) -> dict[str, bool]:
        return {k: v.isChecked() for k, v in self.options.items()}


def filter_vendor_breakdown_fields(
    all_columns: list[str],
    mapping_added_cols: set[str],
    bm_added_cols: set[str],
    search_query: str = "",
) -> list[str]:
    """Return eligible Vendor/Breakdown fields:
    - Original columns from measurement file (always available)
    - Columns from Mapping List: ONLY those containing 'vendor' (case-insensitive)
    - Columns from Build Matrix: ALL columns
    Filtered optionally by `search_query`.
    """
    q = search_query.strip().casefold()
    eligible: list[str] = []
    for col in all_columns:
        if col in mapping_added_cols and col not in bm_added_cols:
            if "vendor" not in col.casefold():
                continue
        if q and q not in col.casefold():
            continue
        eligible.append(col)
    return eligible

"""Shared Qt styling, dialogs, and chart toolbar helpers."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from i18n import DEFAULT_LANGUAGE, tr

APP_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #f1f5f9;
    color: #0f172a;
    font-family: "Helvetica Neue", "PingFang SC", "Segoe UI", "Microsoft YaHei", "Arial Unicode MS", sans-serif;
    font-size: 12px;
}
QFrame#topHeaderBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e2e8f0;
}
QFrame#chartCard, QFrame#tableCard {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
QFrame#chartToolbar {
    background-color: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 9px;
    margin-top: 12px;
    padding: 12px 10px 10px 10px;
    font-weight: 700;
    color: #1e293b;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: #1d4ed8;
    background-color: #ffffff;
}
QLabel {
    color: #334155;
}
QLabel#appTitleLabel {
    font-size: 15px;
    font-weight: 800;
    color: #0f172a;
}
QLabel#versionBadge {
    background-color: #dbeafe;
    color: #1d4ed8;
    border-radius: 9px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#fileBadge {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 4px 8px;
    color: #475569;
    font-size: 11.5px;
}
QLabel#zoomBadge {
    background-color: #e2e8f0;
    color: #1e293b;
    border-radius: 6px;
    padding: 3px 8px;
    font-size: 11.5px;
    font-weight: 600;
}
QLabel#sectionHeader {
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
}
QLabel#subtleHint {
    font-size: 11px;
    color: #64748b;
}
QPushButton {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #f8fafc;
    border-color: #94a3b8;
}
QPushButton:pressed {
    background-color: #e2e8f0;
}
QPushButton:checked {
    background-color: #dbeafe;
    border-color: #2563eb;
    color: #1d4ed8;
}
QPushButton#primaryButton {
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #1d4ed8;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: 700;
}
QPushButton#primaryButton:hover {
    background-color: #1d4ed8;
}
QPushButton#primaryButton:pressed {
    background-color: #1e40af;
}
QPushButton#accentSecondary {
    background-color: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
}
QPushButton#accentSecondary:hover {
    background-color: #dbeafe;
}
QPushButton#modeButton {
    background-color: #f0fdf4;
    color: #15803d;
    border: 1px solid #bbf7d0;
    font-weight: 700;
}
QPushButton#modeButton:hover {
    background-color: #dcfce7;
}
QPushButton#dangerSubtle {
    color: #b91c1c;
    border-color: #fecaca;
    background-color: #fef2f2;
}
QPushButton#dangerSubtle:hover {
    background-color: #fee2e2;
}
QPushButton#miniLinkButton {
    background-color: transparent;
    border: none;
    color: #2563eb;
    padding: 2px 5px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#miniLinkButton:hover {
    text-decoration: underline;
    background-color: #eff6ff;
    border-radius: 4px;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 8px;
    color: #0f172a;
    min-height: 22px;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1.5px solid #2563eb;
}
QListWidget, QTableWidget {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    alternate-background-color: #f8fafc;
    selection-background-color: #dbeafe;
    selection-color: #0f172a;
    gridline-color: #e2e8f0;
}
QHeaderView::section {
    background-color: #f1f5f9;
    color: #334155;
    font-weight: 700;
    padding: 5px 7px;
    border: none;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #cbd5e1;
}
QProgressBar {
    background-color: #e2e8f0;
    border: none;
    border-radius: 4px;
    text-align: center;
    height: 14px;
    font-size: 10px;
    color: #1e293b;
}
QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 4px;
}
QSplitter::handle {
    background-color: #e2e8f0;
}
QSplitter::handle:horizontal {
    width: 4px;
}
QSplitter::handle:vertical {
    height: 4px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
"""


class TableZoomFilter(QObject):
    """Support macOS trackpad pinch and Ctrl+Wheel font zoom on summary/fail tables."""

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
        if event.type() == QEvent.Type.Wheel and (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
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
        self.preview.setHorizontalHeaderLabels([f"Col {chr(65 + c)}" for c in range(max_cols)])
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

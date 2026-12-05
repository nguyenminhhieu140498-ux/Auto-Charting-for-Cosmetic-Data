"""Auto Charting for Cosmetic Data — Modern Multilingual Desktop Application."""
from __future__ import annotations

from pathlib import Path
import sys

from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from PySide6.QtCore import QEvent, QObject, QSettings, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from chart_viewer import ChartPreviewView, figure_to_pixmap
from cosmetic_charts import (
    CHART_TYPES,
    SPEC_COLUMNS,
    analyze_measurements,
    auto_map_units,
    build_spec_rows_from_sheet_limits,
    compose_pass_fail_data,
    compute_row_fail_mask,
    deduplicate_units,
    detect_best_mapping_key,
    detect_group_column,
    detect_key_column,
    export_engineering_charts,
    export_pdf_report,
    fail_sn_list,
    numeric_columns,
    read_insight_raw_sheet,
    read_measurement_sheet,
    render_boxplot_facets,
    render_chart,
    render_facet_chart,
    spec_limits_for_columns,
    vendor_commonality_summary,
)
from i18n import DEFAULT_LANGUAGE, LANGUAGES, tr
from insight_raw_reader import preview_insight_raw_rows
from version import APP_AUTHOR, APP_DISPLAY_TITLE, APP_NAME, APP_VERSION_TAG

DUPLICATE_MODES = [
    ("Keep last + NG", "dup_keep_last_ng"),
    ("Keep last", "dup_keep_last"),
    ("Keep first", "dup_keep_first"),
]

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
    padding: 5px 11px;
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


class _TableZoomFilter(QObject):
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


class AutoChartingWindow(QMainWindow):
    """Main desktop window for Auto Charting for Cosmetic Data."""

    def __init__(self, language: str | None = None):
        super().__init__()
        self._settings = QSettings("HiroNguyen", "AutoChartingForCosmeticData")
        saved_lang = language or str(self._settings.value("language", DEFAULT_LANGUAGE))
        valid_codes = {code for code, _ in LANGUAGES}
        self._lang = saved_lang if saved_lang in valid_codes else DEFAULT_LANGUAGE

        self.setWindowTitle(APP_DISPLAY_TITLE)
        self.resize(1540, 960)
        self.setMinimumSize(1120, 720)
        self._apply_window_icon()

        # Core state
        self.workbook_path: Path | None = None
        self.sheet_name: str = ""
        self.measurement_data: pd.DataFrame | None = None
        self.mapping_data: pd.DataFrame | None = None
        self.mapping_source_label: str = ""
        self.data: pd.DataFrame | None = None
        self.mapping_info: dict | None = None
        self._sheet_limits: dict[str, dict[str, float]] = {}

        # Chart & report state
        self._last_stats: pd.DataFrame | None = None
        self._last_overall: dict | None = None
        self._last_summary: pd.DataFrame = pd.DataFrame()
        self._last_failures: pd.DataFrame = pd.DataFrame()
        self._last_specs: list[dict] = []
        self._chart_figures: dict[str, Figure] = {}
        self._pixmap_cache: dict[str, object] = {}
        self._chart_names: list[str] = []
        self._page: int = 0
        self._chart_data: pd.DataFrame | None = None
        self._full_filtered_data: pd.DataFrame | None = None
        self._chart_context: dict | None = None
        self._fail_selection_ready: bool = False
        self._selected_column_set: set[str] = set()
        self._all_numeric_cols: list[str] = []
        self._child_windows: list[AutoChartingWindow] = []
        self._last_status_key: str = "status_ready"
        self._last_status_kwargs: dict = {}

        self._build_ui()
        self._apply_language()
        self._spec_mode_changed()

    def _apply_window_icon(self) -> None:
        base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        for candidate in (base_dir / "assets" / "app_icon.png", Path(__file__).resolve().parent / "assets" / "app_icon.png"):
            if candidate.exists():
                self.setWindowIcon(QIcon(str(candidate)))
                break

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Top Header Bar ──────────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("topHeaderBar")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 10, 14, 10)
        h_layout.setSpacing(10)

        title_col = QVBoxLayout()
        title_col.setSpacing(1)
        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        self.title_label = QLabel(APP_NAME)
        self.title_label.setObjectName("appTitleLabel")
        self.version_badge = QLabel(APP_VERSION_TAG)
        self.version_badge.setObjectName("versionBadge")
        title_row.addWidget(self.title_label)
        title_row.addWidget(self.version_badge)
        title_row.addStretch(1)
        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("subtleHint")
        title_col.addLayout(title_row)
        title_col.addWidget(self.subtitle_label)
        h_layout.addLayout(title_col)

        h_layout.addSpacing(12)
        self.open_meas_btn = QPushButton()
        self.open_meas_btn.setObjectName("accentSecondary")
        self.open_meas_btn.clicked.connect(self.open_measurements)
        h_layout.addWidget(self.open_meas_btn)

        self.data_label = QLabel()
        self.data_label.setObjectName("fileBadge")
        self.data_label.setMaximumWidth(280)
        h_layout.addWidget(self.data_label)

        self.open_map_btn = QPushButton()
        self.open_map_btn.clicked.connect(self.open_mapping)
        h_layout.addWidget(self.open_map_btn)

        self.mapping_label = QLabel()
        self.mapping_label.setObjectName("fileBadge")
        self.mapping_label.setMaximumWidth(260)
        h_layout.addWidget(self.mapping_label)

        h_layout.addStretch(1)

        self.lang_label = QLabel()
        self.lang_combo = QComboBox()
        for code, display in LANGUAGES:
            self.lang_combo.addItem(display, code)
        idx = next((i for i, (c, _) in enumerate(LANGUAGES) if c == self._lang), 0)
        self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.currentIndexChanged.connect(self._on_language_changed)
        h_layout.addWidget(self.lang_label)
        h_layout.addWidget(self.lang_combo)

        root.addWidget(header)

        # ── Main Body Splitter ──────────────────────────────────────────────
        body_wrap = QWidget()
        body_layout = QVBoxLayout(body_wrap)
        body_layout.setContentsMargins(10, 10, 10, 8)
        body_layout.setSpacing(8)

        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setChildrenCollapsible(False)

        # Left Panel (Scrollable parameter cards)
        self.input_scroll_area = QScrollArea()
        self.input_scroll_area.setObjectName("inputControlsScrollArea")
        self.input_scroll_area.setWidgetResizable(True)
        self.input_scroll_area.setMinimumWidth(490)
        self.input_scroll_area.setMaximumWidth(640)
        self.input_scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.input_scroll_area.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        controls_container = QWidget()
        controls_layout = QVBoxLayout(controls_container)
        controls_layout.setContentsMargins(4, 2, 8, 12)
        controls_layout.setSpacing(10)

        # Card 1: Data & Unit Mapping
        self.grp_mapping = QGroupBox()
        f1 = QFormLayout(self.grp_mapping)
        f1.setSpacing(7)
        self.unit_key = QComboBox()
        self.unit_key.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.unit_key.setMinimumContentsLength(10)
        self.mapping_key = QComboBox()
        self.mapping_key.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.mapping_key.setMinimumContentsLength(10)
        self.lbl_unit_key = QLabel()
        self.lbl_mapping_key = QLabel()
        f1.addRow(self.lbl_unit_key, self.unit_key)
        f1.addRow(self.lbl_mapping_key, self.mapping_key)

        fuzzy_row = QHBoxLayout()
        self.fuzzy_enabled = QCheckBox()
        self.fuzzy_threshold = QSpinBox()
        self.fuzzy_threshold.setRange(50, 100)
        self.fuzzy_threshold.setValue(90)
        self.fuzzy_threshold.setSuffix("%")
        self.fuzzy_threshold.setFixedWidth(74)
        fuzzy_row.addWidget(self.fuzzy_enabled, 1)
        fuzzy_row.addWidget(self.fuzzy_threshold)
        f1.addRow(fuzzy_row)

        self.duplicate_mode = QComboBox()
        self.duplicate_mode.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.duplicate_mode.setMinimumContentsLength(10)
        for internal_mode, _ in DUPLICATE_MODES:
            self.duplicate_mode.addItem(internal_mode, internal_mode)
        self.lbl_dup_mode = QLabel()
        f1.addRow(self.lbl_dup_mode, self.duplicate_mode)

        self.auto_map_btn = QPushButton()
        self.auto_map_btn.setObjectName("accentSecondary")
        self.auto_map_btn.clicked.connect(self.run_mapping)
        f1.addRow(self.auto_map_btn)
        controls_layout.addWidget(self.grp_mapping)

        # Card 2: Vendor & Breakdown Filters
        self.grp_grouping = QGroupBox()
        f2 = QFormLayout(self.grp_grouping)
        f2.setSpacing(7)
        self.vendor_column = QComboBox()
        self.vendor_column.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.vendor_column.setMinimumContentsLength(10)
        self.facet_column = QComboBox()
        self.facet_column.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.facet_column.setMinimumContentsLength(10)
        self.lbl_vendor_field = QLabel()
        self.lbl_breakdown_field = QLabel()
        f2.addRow(self.lbl_vendor_field, self.vendor_column)

        v_box = QVBoxLayout()
        v_box.setSpacing(3)
        v_hdr = QHBoxLayout()
        self.lbl_vendor_values = QLabel()
        self.btn_v_all = QPushButton()
        self.btn_v_all.setObjectName("miniLinkButton")
        self.btn_v_none = QPushButton()
        self.btn_v_none.setObjectName("miniLinkButton")
        self.btn_v_all.clicked.connect(lambda: self._check_all_list(self.vendor_values, True))
        self.btn_v_none.clicked.connect(lambda: self._check_all_list(self.vendor_values, False))
        v_hdr.addWidget(self.lbl_vendor_values)
        v_hdr.addStretch(1)
        v_hdr.addWidget(self.btn_v_all)
        v_hdr.addWidget(self.btn_v_none)
        self.vendor_values = QListWidget()
        self.vendor_values.setMinimumHeight(76)
        self.vendor_values.setMaximumHeight(110)
        v_box.addLayout(v_hdr)
        v_box.addWidget(self.vendor_values)
        f2.addRow(v_box)

        f2.addRow(self.lbl_breakdown_field, self.facet_column)

        b_box = QVBoxLayout()
        b_box.setSpacing(3)
        b_hdr = QHBoxLayout()
        self.lbl_breakdown_values = QLabel()
        self.btn_b_all = QPushButton()
        self.btn_b_all.setObjectName("miniLinkButton")
        self.btn_b_none = QPushButton()
        self.btn_b_none.setObjectName("miniLinkButton")
        self.btn_b_all.clicked.connect(lambda: self._check_all_list(self.facet_values, True))
        self.btn_b_none.clicked.connect(lambda: self._check_all_list(self.facet_values, False))
        b_hdr.addWidget(self.lbl_breakdown_values)
        b_hdr.addStretch(1)
        b_hdr.addWidget(self.btn_b_all)
        b_hdr.addWidget(self.btn_b_none)
        self.facet_values = QListWidget()
        self.facet_values.setMinimumHeight(76)
        self.facet_values.setMaximumHeight(110)
        b_box.addLayout(b_hdr)
        b_box.addWidget(self.facet_values)
        f2.addRow(b_box)
        controls_layout.addWidget(self.grp_grouping)

        # Card 3: Chart Types & Measurement Points
        self.grp_charts = QGroupBox()
        c3 = QVBoxLayout(self.grp_charts)
        c3.setSpacing(6)
        self.lbl_chart_types = QLabel()
        c3.addWidget(self.lbl_chart_types)
        self.chart_checks = QListWidget()
        self.chart_checks.setMinimumHeight(115)
        self.chart_checks.setMaximumHeight(145)
        for idx_c, name in enumerate(CHART_TYPES):
            item = QListWidgetItem(name)
            item.setData(Qt.ItemDataRole.UserRole, name)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if idx_c == 0 else Qt.CheckState.Unchecked)
            self.chart_checks.addItem(item)
        self.chart_checks.itemChanged.connect(self._mark_ready)
        c3.addWidget(self.chart_checks)

        col_hdr = QHBoxLayout()
        self.lbl_numeric_cols = QLabel()
        self.lbl_col_count = QLabel()
        self.lbl_col_count.setObjectName("subtleHint")
        self.btn_col_vis = QPushButton()
        self.btn_col_vis.setObjectName("miniLinkButton")
        self.btn_col_clear = QPushButton()
        self.btn_col_clear.setObjectName("miniLinkButton")
        self.btn_col_vis.clicked.connect(self._select_visible_columns)
        self.btn_col_clear.clicked.connect(self._clear_selected_columns)
        col_hdr.addWidget(self.lbl_numeric_cols)
        col_hdr.addStretch(1)
        col_hdr.addWidget(self.lbl_col_count)
        col_hdr.addWidget(self.btn_col_vis)
        col_hdr.addWidget(self.btn_col_clear)
        c3.addLayout(col_hdr)

        self.numeric_search = QLineEdit()
        self.numeric_search.setClearButtonEnabled(True)
        self.numeric_search.textChanged.connect(self._populate_columns)
        c3.addWidget(self.numeric_search)

        self.columns = QListWidget()
        self.columns.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.columns.setMinimumHeight(155)
        self.columns.itemSelectionChanged.connect(self._sync_selected_columns)
        c3.addWidget(self.columns)
        controls_layout.addWidget(self.grp_charts)

        # Card 4: Specification Limits
        self.grp_specs = QGroupBox()
        s4 = QVBoxLayout(self.grp_specs)
        s4.setSpacing(7)
        mode_row = QHBoxLayout()
        self.single_mode = QRadioButton()
        self.multi_mode = QRadioButton()
        self.single_mode.setChecked(True)
        mode_row.addWidget(self.single_mode)
        mode_row.addWidget(self.multi_mode)
        mode_row.addStretch(1)
        s4.addLayout(mode_row)

        self.single_spec_box = QWidget()
        sf = QFormLayout(self.single_spec_box)
        sf.setContentsMargins(0, 2, 0, 2)
        sf.setSpacing(6)
        self.usl = QLineEdit()
        self.target = QLineEdit()
        self.lsl = QLineEdit()
        self.lbl_usl = QLabel()
        self.lbl_target = QLabel()
        self.lbl_lsl = QLabel()
        sf.addRow(self.lbl_usl, self.usl)
        sf.addRow(self.lbl_target, self.target)
        sf.addRow(self.lbl_lsl, self.lsl)
        s4.addWidget(self.single_spec_box)

        self.multi_spec_box = QWidget()
        mf = QVBoxLayout(self.multi_spec_box)
        mf.setContentsMargins(0, 2, 0, 2)
        mf.setSpacing(6)
        self.spec_table = QTableWidget(0, 5)
        self.spec_table.setMinimumHeight(150)
        self.spec_table.setAlternatingRowColors(True)
        self.spec_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked
            | QAbstractItemView.EditTrigger.EditKeyPressed
            | QAbstractItemView.EditTrigger.AnyKeyPressed
        )
        self.spec_table.setTabKeyNavigation(True)
        self.spec_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        mf.addWidget(self.spec_table)

        spec_btn_row1 = QHBoxLayout()
        self.btn_add_spec = QPushButton()
        self.btn_del_spec = QPushButton()
        self.btn_imp_spec = QPushButton()
        self.btn_exp_spec = QPushButton()
        self.btn_add_spec.clicked.connect(self.add_spec_row)
        self.btn_del_spec.clicked.connect(self.delete_spec_row)
        self.btn_imp_spec.clicked.connect(self.import_specs)
        self.btn_exp_spec.clicked.connect(self.export_specs)
        for btn in (self.btn_add_spec, self.btn_del_spec, self.btn_imp_spec, self.btn_exp_spec):
            spec_btn_row1.addWidget(btn)
        self._spec_buttons = [self.btn_add_spec, self.btn_del_spec, self.btn_imp_spec, self.btn_exp_spec]
        mf.addLayout(spec_btn_row1)

        self.btn_auto_fill_specs = QPushButton()
        self.btn_auto_fill_specs.setObjectName("accentSecondary")
        self.btn_auto_fill_specs.clicked.connect(self.auto_fill_sheet_specs)
        self.btn_auto_fill_specs.setVisible(False)
        mf.addWidget(self.btn_auto_fill_specs)
        s4.addWidget(self.multi_spec_box)
        controls_layout.addWidget(self.grp_specs)

        # Card 5: Build & Export
        self.grp_actions = QGroupBox()
        a5 = QVBoxLayout(self.grp_actions)
        a5.setSpacing(8)
        sample_row = QHBoxLayout()
        self.lbl_max_lines = QLabel()
        self.sample = QLineEdit("350")
        self.sample.setFixedWidth(80)
        sample_row.addWidget(self.lbl_max_lines)
        sample_row.addWidget(self.sample)
        sample_row.addStretch(1)
        a5.addLayout(sample_row)

        self.fail_toggle = QCheckBox()
        self.fail_toggle.setChecked(True)
        self.fail_toggle.stateChanged.connect(self._mark_ready)
        a5.addWidget(self.fail_toggle)

        self.build_button = QPushButton()
        self.build_button.setObjectName("primaryButton")
        self.build_button.clicked.connect(self.build_charts)
        a5.addWidget(self.build_button)

        exp_row = QHBoxLayout()
        self.btn_save_png = QPushButton()
        self.btn_save_pdf = QPushButton()
        self.btn_export_xlsx = QPushButton()
        self.btn_reset = QPushButton()
        self.btn_reset.setObjectName("dangerSubtle")
        self.btn_save_png.clicked.connect(self.save_png)
        self.btn_save_pdf.clicked.connect(self.save_pdf)
        self.btn_export_xlsx.clicked.connect(self.export_excel)
        self.btn_reset.clicked.connect(self.start_over)
        for btn in (self.btn_save_png, self.btn_save_pdf, self.btn_export_xlsx, self.btn_reset):
            exp_row.addWidget(btn)
        a5.addLayout(exp_row)
        controls_layout.addWidget(self.grp_actions)
        controls_layout.addStretch(1)

        self.input_scroll_area.setWidget(controls_container)
        self.main_splitter.addWidget(self.input_scroll_area)

        # ── Right Panel: Chart Preview + Analysis Tables ────────────────────
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(4, 0, 0, 0)
        right_layout.setSpacing(8)

        self.preview_splitter = QSplitter(Qt.Orientation.Vertical)
        self.preview_splitter.setChildrenCollapsible(False)

        # Top: Chart Card with Toolbar + Smooth Viewer
        chart_card = QFrame()
        chart_card.setObjectName("chartCard")
        cc_layout = QVBoxLayout(chart_card)
        cc_layout.setContentsMargins(0, 0, 0, 0)
        cc_layout.setSpacing(0)

        chart_toolbar = QFrame()
        chart_toolbar.setObjectName("chartToolbar")
        tb_layout = QHBoxLayout(chart_toolbar)
        tb_layout.setContentsMargins(10, 6, 10, 6)
        tb_layout.setSpacing(6)

        self.prev = QPushButton("◀")
        self.prev.setFixedWidth(34)
        self.next = QPushButton("▶")
        self.next.setFixedWidth(34)
        self.prev.clicked.connect(lambda: self.show_page(-1))
        self.next.clicked.connect(lambda: self.show_page(1))
        self.page_label = QLabel()
        self.page_label.setStyleSheet("font-weight: 700; color: #1e293b; padding: 0 6px;")

        tb_layout.addWidget(self.prev)
        tb_layout.addWidget(self.page_label)
        tb_layout.addWidget(self.next)
        tb_layout.addStretch(1)

        self.fit_button = QPushButton()
        self.fit_button.setCheckable(True)
        self.fit_button.setChecked(True)
        self.fit_button.clicked.connect(self._on_fit_toggled)

        self.actual_size_button = QPushButton()
        self.actual_size_button.clicked.connect(self._on_actual_size)

        self.zoom_out_button = QPushButton("−")
        self.zoom_out_button.setFixedWidth(32)
        self.zoom_out_button.clicked.connect(lambda: self.chart_view.zoom_by(0.78))

        self.zoom_badge = QLabel("Fit")
        self.zoom_badge.setObjectName("zoomBadge")
        self.zoom_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.zoom_badge.setMinimumWidth(84)

        self.zoom_in_button = QPushButton("+")
        self.zoom_in_button.setFixedWidth(32)
        self.zoom_in_button.clicked.connect(lambda: self.chart_view.zoom_by(1.28))

        self.zoom_reset_button = QPushButton()
        self.zoom_reset_button.clicked.connect(lambda: self.chart_view.fit_to_frame(animated=True))

        tb_layout.addWidget(self.fit_button)
        tb_layout.addWidget(self.actual_size_button)
        tb_layout.addWidget(self.zoom_out_button)
        tb_layout.addWidget(self.zoom_badge)
        tb_layout.addWidget(self.zoom_in_button)
        tb_layout.addWidget(self.zoom_reset_button)
        cc_layout.addWidget(chart_toolbar)

        self.chart_view = ChartPreviewView(self)
        self.chart_view.zoomChanged.connect(self._on_zoom_changed)
        cc_layout.addWidget(self.chart_view, 1)
        self.preview_splitter.addWidget(chart_card)

        # Bottom: Tables horizontal splitter
        tables_splitter = QSplitter(Qt.Orientation.Horizontal)
        tables_splitter.setChildrenCollapsible(False)

        # Summary card
        summary_card = QFrame()
        summary_card.setObjectName("tableCard")
        sc_layout = QVBoxLayout(summary_card)
        sc_layout.setContentsMargins(10, 8, 10, 8)
        sc_layout.setSpacing(5)
        self.vendor_summary_title = QLabel()
        self.vendor_summary_title.setObjectName("sectionHeader")
        self.summary_table = QTableWidget()
        self.summary_table.setAlternatingRowColors(True)
        self.summary_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.summary_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        sc_layout.addWidget(self.vendor_summary_title)
        sc_layout.addWidget(self.summary_table, 1)
        tables_splitter.addWidget(summary_card)

        # Fail SN card
        fail_card = QFrame()
        fail_card.setObjectName("tableCard")
        fc_layout = QVBoxLayout(fail_card)
        fc_layout.setContentsMargins(10, 8, 10, 8)
        fc_layout.setSpacing(5)
        fail_hdr = QHBoxLayout()
        self.fail_title = QLabel()
        self.fail_title.setObjectName("sectionHeader")
        self.btn_clear_fail = QPushButton()
        self.btn_clear_fail.setObjectName("miniLinkButton")
        self.btn_clear_fail.clicked.connect(self._clear_fail_selection)
        fail_hdr.addWidget(self.fail_title)
        fail_hdr.addStretch(1)
        fail_hdr.addWidget(self.btn_clear_fail)
        self.fail_hint = QLabel()
        self.fail_hint.setObjectName("subtleHint")
        self.fail_table = QTableWidget()
        self.fail_table.setAlternatingRowColors(True)
        self.fail_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.fail_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.fail_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.fail_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.fail_table.itemSelectionChanged.connect(self._on_fail_selection_changed)
        fc_layout.addLayout(fail_hdr)
        fc_layout.addWidget(self.fail_hint)
        fc_layout.addWidget(self.fail_table, 1)
        tables_splitter.addWidget(fail_card)
        tables_splitter.setSizes([640, 380])

        self.preview_splitter.addWidget(tables_splitter)
        self.preview_splitter.setStretchFactor(0, 7)
        self.preview_splitter.setStretchFactor(1, 3)
        self.preview_splitter.setSizes([600, 240])
        right_layout.addWidget(self.preview_splitter, 1)

        self.main_splitter.addWidget(right_panel)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setSizes([500, 1040])
        body_layout.addWidget(self.main_splitter, 1)

        # Status bar footer
        status_row = QHBoxLayout()
        status_row.setContentsMargins(2, 2, 2, 0)
        status_row.setSpacing(10)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setFixedWidth(140)
        self.status = QLabel()
        self.version = QLabel()
        self.version.setObjectName("subtleHint")
        self.version.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        status_row.addWidget(self.progress)
        status_row.addWidget(self.status, 3)
        status_row.addWidget(self.version, 2)
        body_layout.addLayout(status_row)

        root.addWidget(body_wrap, 1)

        # Connections
        self.vendor_column.currentTextChanged.connect(self._refresh_filters)
        self.facet_column.currentTextChanged.connect(self._refresh_filters)
        self.single_mode.toggled.connect(self._spec_mode_changed)
        self.multi_mode.toggled.connect(self._spec_mode_changed)

        # Table pinch / Ctrl+wheel zoom
        zoom_targets: dict[QObject, QTableWidget] = {}
        for tbl in (self.summary_table, self.fail_table):
            zoom_targets[tbl] = tbl
            zoom_targets[tbl.viewport()] = tbl
        self._table_zoom_filter = _TableZoomFilter(zoom_targets, self)
        for target in zoom_targets:
            target.installEventFilter(self._table_zoom_filter)

    # ── Localization ────────────────────────────────────────────────────────
    def _t(self, key: str, **kwargs) -> str:
        return tr(key, self._lang, **kwargs)

    def _on_language_changed(self, index: int) -> None:
        code = self.lang_combo.itemData(index)
        if not code or code == self._lang:
            return
        self._lang = str(code)
        self._settings.setValue("language", self._lang)
        self._apply_language()
        # Re-render active charts in the newly selected language cleanly
        if self._full_filtered_data is not None and self._chart_context is not None:
            self._render_composed_chart_data(self._selected_fail_sns() or None)

    def _apply_language(self) -> None:
        self.setWindowTitle(APP_DISPLAY_TITLE)
        self.subtitle_label.setText(self._t("app_subtitle"))
        self.lang_label.setText(self._t("language_label"))
        self.open_meas_btn.setText(self._t("open_measurements"))
        self.open_map_btn.setText(self._t("open_mapping"))
        if self.measurement_data is None:
            self.data_label.setText(self._t("meas_not_loaded"))
        if self.mapping_data is None:
            self.mapping_label.setText(self._t("mapping_optional"))

        self.grp_mapping.setTitle(self._t("sec_data_mapping"))
        self.grp_grouping.setTitle(self._t("sec_grouping"))
        self.grp_charts.setTitle(self._t("sec_charts_columns"))
        self.grp_specs.setTitle(self._t("sec_specs"))
        self.grp_actions.setTitle(self._t("sec_actions"))

        self.lbl_unit_key.setText(self._t("unit_key_data"))
        self.lbl_mapping_key.setText(self._t("unit_key_mapping"))
        self.fuzzy_enabled.setText(self._t("fuzzy_enable"))
        self.lbl_dup_mode.setText(self._t("duplicate_mode"))
        cur_dup = self.duplicate_mode.currentData()
        self.duplicate_mode.blockSignals(True)
        for i, (internal_val, tkey) in enumerate(DUPLICATE_MODES):
            self.duplicate_mode.setItemText(i, self._t(tkey))
            self.duplicate_mode.setItemData(i, internal_val)
        if cur_dup:
            idx = self.duplicate_mode.findData(cur_dup)
            if idx >= 0:
                self.duplicate_mode.setCurrentIndex(idx)
        self.duplicate_mode.blockSignals(False)

        self.auto_map_btn.setText(self._t("auto_map_btn"))
        self.lbl_vendor_field.setText(self._t("vendor_field"))
        self.lbl_vendor_values.setText(self._t("vendor_values"))
        self.lbl_breakdown_field.setText(self._t("breakdown_field"))
        self.lbl_breakdown_values.setText(self._t("breakdown_values"))
        for b in (self.btn_v_all, self.btn_b_all):
            b.setText(self._t("select_all"))
        for b in (self.btn_v_none, self.btn_b_none):
            b.setText(self._t("select_none"))

        self.lbl_chart_types.setText(self._t("chart_types_label"))
        self.chart_checks.blockSignals(True)
        for i in range(self.chart_checks.count()):
            item = self.chart_checks.item(i)
            chart_id = item.data(Qt.ItemDataRole.UserRole)
            item.setText(self._t(f"chart_{chart_id}"))
        self.chart_checks.blockSignals(False)

        self.lbl_numeric_cols.setText(self._t("numeric_columns"))
        self.numeric_search.setPlaceholderText(self._t("find_measurements"))
        self.btn_col_vis.setText(self._t("select_visible"))
        self.btn_col_clear.setText(self._t("clear_selection"))
        self._update_column_counter()

        self.single_mode.setText(self._t("single_spec"))
        self.multi_mode.setText(self._t("multi_spec"))
        self.lbl_usl.setText(self._t("usl"))
        self.lbl_target.setText(self._t("target_nominal"))
        self.lbl_lsl.setText(self._t("lsl"))
        self.spec_table.setHorizontalHeaderLabels([
            self._t("col_start_point"),
            self._t("col_end_point"),
            "USL",
            "Target",
            "LSL",
        ])
        self.btn_add_spec.setText(self._t("add_spec_row"))
        self.btn_del_spec.setText(self._t("delete_spec_row"))
        self.btn_imp_spec.setText(self._t("import_csv"))
        self.btn_exp_spec.setText(self._t("export_csv"))
        self.btn_auto_fill_specs.setText(self._t("auto_fill_sheet_specs"))

        self.lbl_max_lines.setText(self._t("max_lines"))
        self.fail_toggle.setText(self._t("show_fail_toggle"))
        self.build_button.setText(self._t("build_chart"))
        self.btn_save_png.setText(self._t("save_png"))
        self.btn_save_pdf.setText(self._t("save_pdf"))
        self.btn_export_xlsx.setText(self._t("export_excel"))
        self.btn_reset.setText(self._t("start_over"))

        self.fit_button.setText(self._t("fit_to_frame"))
        self.actual_size_button.setText(self._t("actual_size"))
        self.zoom_in_button.setToolTip(self._t("zoom_in"))
        self.zoom_out_button.setToolTip(self._t("zoom_out"))
        self.zoom_reset_button.setText(self._t("zoom_reset"))
        self.chart_view.set_empty_text(self._t("empty_preview_title"), self._t("empty_preview_hint"))

        self.vendor_summary_title.setText(self._t("vendor_commonality_title"))
        self.fail_title.setText(self._t("fail_sn_title"))
        self.fail_hint.setText(self._t("fail_sn_hint"))
        self.btn_clear_fail.setText(self._t("clear_fail_sel"))
        self._apply_summary_headers()
        self._apply_fail_headers()

        if self._chart_names:
            cur_name = self._chart_names[self._page]
            self.page_label.setText(
                self._t("chart_page_fmt", idx=self._page + 1, total=len(self._chart_names), name=self._t(f"chart_{cur_name}"))
            )
        else:
            self.page_label.setText(self._t("chart_page_empty"))

        self.version.setText(self._t("version_footer", app_name=APP_NAME, version=APP_VERSION_TAG, author=APP_AUTHOR))
        if self._last_status_key:
            self.status.setText(self._t(self._last_status_key, **self._last_status_kwargs))

    # ── Status & Error Helpers ──────────────────────────────────────────────
    def _progress(self, value: int, message: str, *, status_key: str | None = None, status_kwargs: dict | None = None) -> None:
        self.progress.setValue(value)
        self.status.setText(message)
        if status_key is not None:
            self._last_status_key = status_key
            self._last_status_kwargs = dict(status_kwargs or {})
        else:
            self._last_status_key = ""
        QApplication.processEvents()

    def _error(self, message: str) -> None:
        self.progress.setValue(0)
        self.status.setText(f"ERROR — {message}")
        QMessageBox.critical(self, self._t("error_title"), message)

    # ── Preview Zoom Callbacks ──────────────────────────────────────────────
    def _on_fit_toggled(self, checked: bool) -> None:
        self.chart_view.set_fit_mode(checked)

    def _on_actual_size(self) -> None:
        self.chart_view.zoom_actual_size()

    def _on_zoom_changed(self, scale: float, is_fit: bool) -> None:
        self.fit_button.blockSignals(True)
        self.fit_button.setChecked(is_fit)
        self.fit_button.blockSignals(False)
        pct = int(round(scale * 100))
        self.zoom_badge.setText(f"{self._t('fit_to_frame')} · {pct}%" if is_fit else f"{pct}%")

    # ── File Loading ────────────────────────────────────────────────────────
    def _read_measurement(self, path: str, sheet: str):
        return read_measurement_sheet(path, sheet, return_limits=True)

    def open_measurements(self) -> None:
        try:
            path, _ = QFileDialog.getOpenFileName(
                self, self._t("dlg_open_meas"), "", "Excel (*.xlsx *.xlsm)"
            )
            if not path:
                return
            template, ok = QInputDialog.getItem(
                self,
                self._t("dlg_select_template"),
                self._t("dlg_template_prompt"),
                ["Fleet Data - PE Format", "Fleet Data - Insight Raw"],
                0,
                False,
            )
            if not ok:
                return
            sheets = pd.ExcelFile(path).sheet_names
            dialog = MultiSheetDialog(sheets, self._lang, self)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            chosen = dialog.selected()
            if not chosen:
                return

            header_row = None
            if template == "Fleet Data - Insight Raw":
                preview_rows, suggested = preview_insight_raw_rows(path, chosen[0])
                hdr_dialog = InsightHeaderDialog(preview_rows, suggested, self._lang, self)
                if hdr_dialog.exec() != QDialog.DialogCode.Accepted:
                    return
                header_row = hdr_dialog.header_row()

            if len(chosen) > 1 and QMessageBox.question(
                self,
                self._t("dlg_select_sheets_title"),
                self._t("dlg_multi_sheets_q", count=len(chosen)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            ) == QMessageBox.StandardButton.Cancel:
                return

            for sheet in chosen:
                if template == "Fleet Data - PE Format":
                    frame, limits, skipped = self._read_measurement(path, sheet)
                else:
                    frame = read_insight_raw_sheet(path, sheet, header_row)
                    limits, skipped = {}, 0
                if len(chosen) == 1:
                    self._set_measurements(Path(path), frame, sheet, limits=limits, skipped_limit_rows=skipped)
                else:
                    child = AutoChartingWindow(language=self._lang)
                    child._set_measurements(Path(path), frame, sheet, limits=limits, skipped_limit_rows=skipped)
                    child.show()
                    self._child_windows.append(child)
        except Exception as exc:
            self._error(str(exc))

    def _set_measurements(
        self,
        path: Path,
        frame: pd.DataFrame,
        sheet: str,
        *,
        limits: dict[str, dict[str, float]] | None = None,
        skipped_limit_rows: int = 0,
    ) -> None:
        self.workbook_path = path
        self.sheet_name = sheet
        self.measurement_data = frame
        self.data = frame.copy()
        self._sheet_limits = dict(limits or {})
        self.btn_auto_fill_specs.setVisible(bool(self._sheet_limits))
        self.data_label.setText(f"{path.name} — {sheet} ({len(frame):,})")
        self._selected_column_set.clear()
        self._refresh_controls()
        extra = self._t("status_skipped_limits", n=skipped_limit_rows) if skipped_limit_rows else ""
        self._progress(100, self._t("status_loaded_rows", rows=len(frame), sheet=sheet, extra=extra))

    def open_mapping(self) -> None:
        try:
            path, _ = QFileDialog.getOpenFileName(
                self, self._t("dlg_open_map"), "", "Excel (*.xlsx *.xlsm)"
            )
            if not path:
                return
            sheets = pd.ExcelFile(path).sheet_names
            sheet = sheets[0]
            if len(sheets) > 1:
                sheet, ok = QInputDialog.getItem(self, self._t("dlg_open_map"), "Sheet:", sheets, 0, False)
                if not ok:
                    return
            self.mapping_data = pd.read_excel(path, sheet_name=sheet)
            self.mapping_label.setText(f"{Path(path).name} — {sheet}")
            self._refresh_mapping_key_combo()
            self._progress(100, self._t("status_mapping_loaded", rows=len(self.mapping_data)))
        except Exception as exc:
            self._error(str(exc))

    # ── Controls & Filters ──────────────────────────────────────────────────
    @staticmethod
    def _combo(combo: QComboBox, names: list[str], selected: str = "") -> None:
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("")
        combo.addItems(names)
        if selected in names:
            combo.setCurrentText(selected)
        combo.blockSignals(False)

    def _refresh_mapping_key_combo(self) -> None:
        if self.mapping_data is None:
            return
        best = detect_best_mapping_key(self.measurement_data, self.unit_key.currentText(), self.mapping_data) or ""
        self._combo(self.mapping_key, [str(c) for c in self.mapping_data.columns], best)

    def _refresh_controls(self) -> None:
        if self.measurement_data is None or self.data is None:
            return
        prev_unit_key = self.unit_key.currentText()
        detected_key = detect_key_column(self.measurement_data) or ""
        self._combo(
            self.unit_key,
            [str(c) for c in self.measurement_data.columns],
            prev_unit_key if prev_unit_key in self.measurement_data.columns else detected_key,
        )
        self._refresh_mapping_key_combo()

        names = [str(c) for c in self.data.columns]
        prev_vendor = self.vendor_column.currentText()
        vendor_sel = prev_vendor if prev_vendor in names else (detect_group_column(self.data) or "")
        self._combo(self.vendor_column, names, vendor_sel)

        prev_facet = self.facet_column.currentText()
        facet_auto = next(
            (c for c in names if c.casefold().replace("_", " ") in {
                "trackpad vendor", "trackpad", "build matrix", "bm", "product", "station", "config", "configs"
            }),
            "",
        )
        self._combo(self.facet_column, names, prev_facet if prev_facet in names else facet_auto)

        self._all_numeric_cols = numeric_columns(self.data)
        self._selected_column_set &= set(self._all_numeric_cols)
        self._populate_columns()
        self._refresh_filters()

    def _populate_columns(self, *_) -> None:
        if self.data is None:
            return
        q = self.numeric_search.text().strip().casefold()
        self.columns.blockSignals(True)
        self.columns.clear()
        for name in self._all_numeric_cols:
            if q and q not in name.casefold():
                continue
            item = QListWidgetItem(name)
            self.columns.addItem(item)
            if name in self._selected_column_set:
                item.setSelected(True)
        self.columns.blockSignals(False)
        self._update_column_counter()

    def _sync_selected_columns(self) -> None:
        # Preserve selections for currently hidden (filtered-out) items while updating visible ones!
        visible = {self.columns.item(i).text() for i in range(self.columns.count())}
        visible_selected = {i.text() for i in self.columns.selectedItems()}
        self._selected_column_set = (self._selected_column_set - visible) | visible_selected
        self._update_column_counter()
        self._mark_ready()

    def _select_visible_columns(self) -> None:
        self.columns.blockSignals(True)
        for i in range(self.columns.count()):
            item = self.columns.item(i)
            item.setSelected(True)
            self._selected_column_set.add(item.text())
        self.columns.blockSignals(False)
        self._update_column_counter()
        self._mark_ready()

    def _clear_selected_columns(self) -> None:
        self._selected_column_set.clear()
        self.columns.blockSignals(True)
        self.columns.clearSelection()
        self.columns.blockSignals(False)
        self._update_column_counter()
        self._mark_ready()

    def _update_column_counter(self) -> None:
        self.lbl_col_count.setText(
            self._t("selected_count", selected=len(self._selected_column_set), total=len(self._all_numeric_cols))
        )

    def selected_columns(self) -> list[str]:
        """Return selected measurement columns in their natural workbook X-axis order."""
        if not self._all_numeric_cols:
            return [i.text() for i in self.columns.selectedItems()]
        return [c for c in self._all_numeric_cols if c in self._selected_column_set]

    def _refresh_filters(self, *_) -> None:
        if self.data is None:
            return
        for widget, col in ((self.vendor_values, self.vendor_column.currentText()), (self.facet_values, self.facet_column.currentText())):
            widget.clear()
            if col and col in self.data:
                vals = sorted(self.data[col].astype("object").where(self.data[col].notna(), "(blank)").astype(str).unique())
                has_non_blank = any(v != "(blank)" for v in vals)
                for v in vals:
                    it = QListWidgetItem(v)
                    it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    # Uncheck "(blank)" by default when real values exist to prevent empty panels
                    checked = not (v == "(blank)" and has_non_blank)
                    it.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
                    widget.addItem(it)

    @staticmethod
    def _check_all_list(widget: QListWidget, checked: bool) -> None:
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        for i in range(widget.count()):
            widget.item(i).setCheckState(state)

    @staticmethod
    def checked(widget: QListWidget) -> list[str]:
        return [
            widget.item(i).text()
            for i in range(widget.count())
            if widget.item(i).checkState() == Qt.CheckState.Checked
        ]

    def run_mapping(self) -> None:
        if self.measurement_data is None or self.mapping_data is None:
            self._error(self._t("err_load_both_first"))
            return
        try:
            self.data, self.mapping_info = auto_map_units(
                self.measurement_data,
                self.mapping_data,
                self.unit_key.currentText(),
                self.mapping_key.currentText(),
                fuzzy=self.fuzzy_enabled.isChecked(),
                fuzzy_threshold=self.fuzzy_threshold.value(),
            )
            self._refresh_controls()
            self._progress(
                100,
                self._t(
                    "status_mapped",
                    matched=self.mapping_info["matched_rows"],
                    total=self.mapping_info["unit_rows"],
                    rate=self.mapping_info["match_rate_pct"],
                    fuzzy=self.mapping_info["fuzzy_matches"],
                ),
            )
        except Exception as exc:
            self._error(str(exc))

    # ── Specification Limits ────────────────────────────────────────────────
    def _spec_mode_changed(self, *_) -> None:
        multi = self.multi_mode.isChecked()
        self.single_spec_box.setVisible(not multi)
        self.multi_spec_box.setVisible(multi)
        self.btn_auto_fill_specs.setVisible(multi and bool(self._sheet_limits))

    def add_spec_row(self) -> None:
        row = self.spec_table.rowCount()
        self.spec_table.insertRow(row)
        for c in range(5):
            self.spec_table.setItem(row, c, QTableWidgetItem(""))

    def delete_spec_row(self) -> None:
        row = self.spec_table.currentRow()
        if row >= 0:
            self.spec_table.removeRow(row)

    def _spec_rows(self) -> list[dict[str, str]]:
        rows = []
        for r in range(self.spec_table.rowCount()):
            rows.append({
                name: (self.spec_table.item(r, c).text().strip() if self.spec_table.item(r, c) else "")
                for c, name in enumerate(SPEC_COLUMNS)
            })
        return rows

    def auto_fill_sheet_specs(self) -> None:
        cols = self.selected_columns()
        if not cols:
            self._error(self._t("err_select_cols"))
            return
        rows = build_spec_rows_from_sheet_limits(cols, self._sheet_limits)
        if not rows:
            self._progress(0, self._t("status_no_sheet_specs"))
            return
        self.spec_table.setRowCount(len(rows))
        for r, record in enumerate(rows):
            for c, col_name in enumerate(SPEC_COLUMNS):
                self.spec_table.setItem(r, c, QTableWidgetItem(str(record.get(col_name, ""))))
        self._progress(100, self._t("status_auto_filled_specs", count=len(rows)))

    def import_specs(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, self._t("import_csv"), "", "CSV (*.csv)")
        if not path:
            return
        try:
            lines = Path(path).read_text(encoding="utf-8-sig", errors="replace").splitlines()
            if not lines:
                raise ValueError("CSV file is empty.")
            first_line = lines[0]
            separator = max((",", ";", "\t"), key=lambda cand: first_line.count(cand))
            frame = pd.read_csv(path, sep=separator, decimal="," if separator == ";" else ".", encoding="utf-8-sig")
            frame.columns = [str(c).strip() for c in frame.columns]
            missing = [c for c in SPEC_COLUMNS if c not in frame.columns]
            if missing:
                raise ValueError("CSV missing columns: " + ", ".join(missing))
            self.spec_table.setRowCount(len(frame))
            for r, (_, vals) in enumerate(frame.iterrows()):
                for c, name in enumerate(SPEC_COLUMNS):
                    v = vals[name]
                    self.spec_table.setItem(r, c, QTableWidgetItem("" if pd.isna(v) else str(v)))
            self._progress(100, self._t("status_imported_specs", count=len(frame)))
        except Exception as exc:
            self._error(str(exc))

    def export_specs(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, self._t("export_csv"), "multi_specs.csv", "CSV (*.csv)")
        if path:
            pd.DataFrame(self._spec_rows(), columns=SPEC_COLUMNS).to_csv(path, index=False)
            self._progress(100, self._t("status_exported_specs", path=path))

    def _mark_ready(self, *_) -> None:
        if self.data is not None:
            self.status.setText(self._t("status_selection_changed"))

    def _checked_charts(self) -> list[str]:
        result = []
        for i in range(self.chart_checks.count()):
            item = self.chart_checks.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                result.append(str(item.data(Qt.ItemDataRole.UserRole) or item.text()))
        return result

    @staticmethod
    def _number(widget: QLineEdit) -> float | None:
        text = widget.text().strip()
        if not text:
            return None
        val = float(text)
        if not np.isfinite(val):
            raise ValueError("Spec values must be finite.")
        return val

    # ── Chart Building & Pass/Fail Composition ──────────────────────────────
    def build_charts(self) -> None:
        if self.data is None:
            self._error(self._t("err_load_meas_first"))
            return
        columns = self.selected_columns()
        charts = self._checked_charts()
        if not columns:
            self._error(self._t("err_select_cols"))
            return
        if not charts:
            self._error(self._t("err_select_chart"))
            return

        try:
            self._progress(15, "Computing specifications & filters…")
            is_multi = self.multi_mode.isChecked()
            usl = None if is_multi else self._number(self.usl)
            target = None if is_multi else self._number(self.target)
            lsl = None if is_multi else self._number(self.lsl)
            spec_mode = "Multi Spec" if is_multi else "Single Spec"
            specs = spec_limits_for_columns(columns, spec_mode, usl, target, lsl, self._spec_rows())

            vals = self.data[columns].apply(pd.to_numeric, errors="coerce")
            fail_mask = compute_row_fail_mask(vals, columns, specs=specs)
            key = self.unit_key.currentText()
            dup_mode = str(self.duplicate_mode.currentData() or "Keep last + NG")
            dedup = deduplicate_units(self.data, key, dup_mode, fail_mask.to_numpy())
            cols = [c for c in columns if c in dedup]

            vendor = self.vendor_column.currentText()
            facet = self.facet_column.currentText()
            filtered = dedup.copy()
            vsel = self.checked(self.vendor_values)
            fsel = self.checked(self.facet_values)
            if vendor and vendor in filtered:
                v_series = filtered[vendor].astype("object").where(filtered[vendor].notna(), "(blank)").astype(str)
                filtered = filtered.loc[v_series.isin(vsel)]
            if facet and facet in filtered:
                f_series = filtered[facet].astype("object").where(filtered[facet].notna(), "(blank)").astype(str)
                filtered = filtered.loc[f_series.isin(fsel)]
            if filtered.empty:
                raise ValueError(self._t("err_no_rows"))

            limit = max(25, int(self.sample.text().strip() or "350"))
            self._full_filtered_data = filtered.copy()
            self._chart_context = {
                "key": key,
                "columns": cols,
                "specs": specs,
                "usl": usl,
                "lsl": lsl,
                "target": target,
                "spec_mode": spec_mode,
                "vendor": vendor,
                "facet": facet,
                "vendor_values": vsel,
                "facet_values": fsel,
                "sample_limit": limit,
                "highlight_oos": self.fail_toggle.isChecked(),
                "chart_names": list(charts),
            }
            self._chart_names = list(charts)
            self._page = 0

            self._progress(45, "Calculating statistics & commonality…")
            self._last_stats, self._last_overall = analyze_measurements(filtered, cols, usl, lsl, specs=specs)
            self._last_summary = vendor_commonality_summary(filtered, cols, vendor, facet, usl, lsl, specs=specs)
            self._last_failures = (
                fail_sn_list(filtered, cols, key, specs)
                if self.fail_toggle.isChecked()
                else pd.DataFrame(columns=["Fail SN", "Fail position", "Fail value"])
            )
            self._last_specs = specs

            self._show_table(self.summary_table, self._last_summary)
            self._apply_summary_headers()
            self._fail_selection_ready = False
            self._show_table(self.fail_table, self._last_failures)
            self._apply_fail_headers()
            self.fail_table.clearSelection()
            self._fail_selection_ready = True

            self._progress(75, "Rendering high-DPI charts…")
            self._render_composed_chart_data(None)

            # Summary counts for status bar
            filtered_vals = filtered[cols].apply(pd.to_numeric, errors="coerce")
            filtered_fail_mask = compute_row_fail_mask(filtered_vals, cols, specs=specs)
            n_total = len(filtered)
            n_fail = int(filtered_fail_mask.sum())
            n_pass = n_total - n_fail
            has_spec = any(s.get("USL") is not None or s.get("LSL") is not None for s in specs)
            yield_str = f"{(n_pass / n_total * 100):.2f}%" if (n_total and has_spec) else "N/A"
            status_kw = dict(
                pages=len(charts),
                units=n_total,
                passed=n_pass,
                failed=n_fail,
                yield_str=yield_str,
            )
            self._progress(100, self._t("status_charts_ready", **status_kw), status_key="status_charts_ready", status_kwargs=status_kw)
        except Exception as exc:
            self._error(str(exc))

    def _render_composed_chart_data(self, selected_fail_sns: list[str] | None) -> None:
        source = self._full_filtered_data
        ctx = self._chart_context
        if source is None or source.empty or ctx is None:
            return
        chart_data = compose_pass_fail_data(
            source, ctx["key"], ctx["columns"], ctx["specs"], selected_fail_sns
        )
        figures: dict[str, Figure] = {}
        for chart_name in ctx["chart_names"]:
            figure = Figure(figsize=(13, 7.2), dpi=160)
            common = dict(
                usl=ctx["usl"],
                lsl=ctx["lsl"],
                target=ctx["target"],
                spec_ranges=ctx["specs"],
                spec_mode=ctx["spec_mode"],
                figure=figure,
                lang=self._lang,
            )
            if chart_name == "Multi-Line Trend Chart" and ctx["vendor"]:
                render_facet_chart(
                    chart_data,
                    ctx["columns"],
                    vendor_column=ctx["vendor"],
                    facet_column=ctx["facet"],
                    sample_limit=ctx["sample_limit"],
                    vendor_values=ctx["vendor_values"],
                    facet_values=ctx["facet_values"],
                    highlight_oos=ctx["highlight_oos"],
                    **common,
                )
            elif chart_name == "Box Plot by Vendor" and ctx["vendor"]:
                render_boxplot_facets(
                    chart_data,
                    ctx["columns"],
                    vendor_column=ctx["vendor"],
                    facet_column=ctx["facet"],
                    vendor_values=ctx["vendor_values"],
                    facet_values=ctx["facet_values"],
                    **common,
                )
            else:
                render_chart(
                    chart_data,
                    ctx["columns"],
                    chart_name,
                    group_column=ctx["vendor"],
                    id_column=ctx["key"],
                    sample_limit=ctx["sample_limit"],
                    highlight_oos=ctx["highlight_oos"],
                    **common,
                )
            figures[chart_name] = figure

        self._chart_figures = figures
        self._pixmap_cache.clear()
        self._chart_data = chart_data
        self._render_page(animate=True)

    def _render_page(self, *, animate: bool = True) -> None:
        if not self._chart_names:
            return
        self._page = self._page % len(self._chart_names)
        name = self._chart_names[self._page]
        fig = self._chart_figures.get(name)
        if fig is None:
            return
        pixmap = self._pixmap_cache.get(name)
        if pixmap is None:
            pixmap = figure_to_pixmap(fig, dpi=180)
            self._pixmap_cache[name] = pixmap
        self.chart_view.set_pixmap(pixmap, animate=animate)
        self.page_label.setText(
            self._t("chart_page_fmt", idx=self._page + 1, total=len(self._chart_names), name=self._t(f"chart_{name}"))
        )

    def show_page(self, delta: int) -> None:
        if not self._chart_names:
            return
        self._page = (self._page + delta) % len(self._chart_names)
        self._render_page(animate=True)

    def _selected_fail_sns(self) -> list[str]:
        selected = []
        if self.fail_table.selectionModel() is None:
            return selected
        for index in self.fail_table.selectionModel().selectedRows():
            item = self.fail_table.item(index.row(), 0)
            if item is not None and item.text().strip():
                selected.append(item.text().strip())
        return selected

    def _on_fail_selection_changed(self) -> None:
        if not self._fail_selection_ready or not self.fail_toggle.isChecked():
            return
        selected = self._selected_fail_sns()
        self._render_composed_chart_data(selected or None)
        if selected and self._full_filtered_data is not None and self._chart_context is not None:
            vals = self._full_filtered_data[self._chart_context["columns"]].apply(pd.to_numeric, errors="coerce")
            fail_mask = compute_row_fail_mask(vals, self._chart_context["columns"], specs=self._chart_context["specs"])
            n_pass = int((~fail_mask).sum())
            self.status.setText(self._t("status_fail_overlay", passed=n_pass, sel=len(set(selected))))

    def _clear_fail_selection(self) -> None:
        self.fail_table.clearSelection()

    # ── Tables Rendering ────────────────────────────────────────────────────
    def _show_table(self, table: QTableWidget, frame: pd.DataFrame) -> None:
        table.clear()
        shown = frame.head(500)
        table.setRowCount(len(shown))
        table.setColumnCount(len(frame.columns))
        table.setHorizontalHeaderLabels([str(c) for c in frame.columns])
        for r, row in enumerate(shown.itertuples(index=False, name=None)):
            for c, v in enumerate(row):
                col_name = str(frame.columns[c])
                if pd.isna(v):
                    text = ""
                elif isinstance(v, (float, np.floating)) and "%" in col_name:
                    text = f"{v:,.2f}%"
                elif isinstance(v, (float, np.floating)):
                    text = f"{v:,.4g}"
                else:
                    text = str(v)
                item = QTableWidgetItem(text)
                if "Fail" in col_name and isinstance(v, (int, float, np.number)) and v > 0:
                    item.setForeground(QColor("#dc2626"))
                table.setItem(r, c, item)
        table.resizeColumnsToContents()

    def _apply_summary_headers(self) -> None:
        if self.summary_table.columnCount() != 7:
            return
        vendor_field = self.vendor_column.currentText() or "Vendor"
        breakdown_field = self.facet_column.currentText() or self._t("all_units")
        self.summary_table.setHorizontalHeaderLabels([
            self._t("header_vendor_value", field=vendor_field),
            self._t("header_breakdown_value", field=breakdown_field),
            self._t("col_fail_n"),
            self._t("col_fail_pct"),
            self._t("col_pass_n"),
            self._t("col_pass_pct"),
            self._t("col_total_n"),
        ])
        self.summary_table.resizeColumnsToContents()

    def _apply_fail_headers(self) -> None:
        if self.fail_table.columnCount() != 3:
            return
        self.fail_table.setHorizontalHeaderLabels([
            self._t("col_fail_sn"),
            self._t("col_fail_pos"),
            self._t("col_fail_val"),
        ])
        self.fail_table.resizeColumnsToContents()

    # ── Export & Reset ──────────────────────────────────────────────────────
    def _export_options(self) -> dict[str, bool] | None:
        dlg = ExportOptionsDialog(not self._last_failures.empty, self._lang, self)
        return dlg.selected() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def save_png(self) -> None:
        if not self._chart_figures:
            self._error(self._t("err_build_first"))
            return
        default_name = f"Cosmetic_Chart_{APP_VERSION_TAG}.png"
        path, _ = QFileDialog.getSaveFileName(self, self._t("save_png"), default_name, "PNG (*.png)")
        if path:
            fig = self._chart_figures[self._chart_names[self._page]]
            fig.savefig(path, dpi=240, bbox_inches="tight", facecolor="#ffffff")
            self._progress(100, self._t("status_saved_png", path=path))

    def save_pdf(self) -> None:
        self._save_report("pdf")

    def export_excel(self) -> None:
        self._save_report("xlsx")

    def _save_report(self, kind: str) -> None:
        if not self._chart_figures:
            self._error(self._t("err_build_first"))
            return
        opts = self._export_options()
        if opts is None:
            self.status.setText(self._t("status_export_cancelled"))
            return
        default_name = f"Cosmetic_Data_Report_{APP_VERSION_TAG}.{kind}"
        path, _ = QFileDialog.getSaveFileName(
            self,
            self._t("save_pdf" if kind == "pdf" else "export_excel"),
            default_name,
            f"{kind.upper()} (*.{kind})",
        )
        if not path:
            return
        try:
            figs = self._chart_figures if opts["charts"] else {}
            summary = self._last_summary if opts["summary"] else pd.DataFrame()
            stats = self._last_stats if opts["stats"] else pd.DataFrame()
            fails = self._last_failures if opts["failures"] else pd.DataFrame()
            if kind == "pdf":
                out = export_pdf_report(
                    path,
                    figs,
                    summary,
                    self._last_overall,
                    f"{APP_DISPLAY_TITLE} Report",
                    stats=stats,
                    failures=fails,
                    include_charts=opts["charts"],
                    include_summary=opts["summary"],
                    include_stats=opts["stats"],
                    include_failures=opts["failures"],
                )
            else:
                out = export_engineering_charts(
                    path,
                    figs,
                    stats,
                    self._last_overall,
                    summary,
                    pd.DataFrame(self._last_specs),
                    mapped_data=self._chart_data,
                    failures=fails,
                    include_charts=opts["charts"],
                    include_summary=opts["summary"],
                    include_stats=opts["stats"],
                    include_failures=opts["failures"],
                    include_data=opts["data"],
                )
            self._progress(100, self._t("status_exported_report", path=out))
            answer = QMessageBox.question(
                self,
                self._t("dlg_open_report_title"),
                self._t("dlg_open_report_msg", path=out),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer == QMessageBox.StandardButton.Yes:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(out).resolve())))
        except Exception as exc:
            self._error(str(exc))

    def start_over(self) -> None:
        self.measurement_data = None
        self.mapping_data = None
        self.data = None
        self.mapping_info = None
        self._sheet_limits = {}
        self._last_stats = None
        self._last_overall = None
        self._last_summary = pd.DataFrame()
        self._last_failures = pd.DataFrame()
        self._last_specs = []
        self._chart_figures = {}
        self._pixmap_cache.clear()
        self._chart_names = []
        self._chart_data = None
        self._full_filtered_data = None
        self._chart_context = None
        self._selected_column_set.clear()
        self._all_numeric_cols = []
        self._fail_selection_ready = False

        self.data_label.setText(self._t("meas_not_loaded"))
        self.mapping_label.setText(self._t("mapping_optional"))
        for combo in (self.unit_key, self.mapping_key, self.vendor_column, self.facet_column):
            combo.clear()
        for lst in (self.vendor_values, self.facet_values, self.columns):
            lst.clear()
        self.numeric_search.clear()
        self.usl.clear()
        self.target.clear()
        self.lsl.clear()
        self.spec_table.setRowCount(0)
        self.btn_auto_fill_specs.setVisible(False)
        self.summary_table.clear()
        self.summary_table.setRowCount(0)
        self.summary_table.setColumnCount(0)
        self.fail_table.clear()
        self.fail_table.setRowCount(0)
        self.fail_table.setColumnCount(0)
        self.chart_view.clear_chart()
        self.page_label.setText(self._t("chart_page_empty"))
        self._update_column_counter()
        self._progress(0, self._t("status_reset"))


# Compatibility alias
EngineeringChartWindow = AutoChartingWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_DISPLAY_TITLE)
    app.setStyleSheet(APP_STYLESHEET)
    window = AutoChartingWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

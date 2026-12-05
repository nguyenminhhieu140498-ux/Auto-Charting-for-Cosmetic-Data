"""Offscreen PySide6 UI tests: multilingual switching, Fit-to-Frame zoom, Multi-Spec & Fail overlay."""
from __future__ import annotations

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import pandas as pd
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QTableWidgetItem

from auto_charting_app import AutoChartingWindow
from version import APP_DISPLAY_TITLE


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


def _sample_frame():
    return pd.DataFrame({
        "SN": ["P1", "P2", "P3", "F1"],
        "Vendor": ["EVW", "EVW", "FX", "FX"],
        "Breakdown": ["B1", "B2", "B1", "B1"],
        "11AA": [0.01, 0.02, -0.01, 0.15],
        "11AB": [0.00, 0.01, 0.02, 0.03],
        "11AD": [0.05, 0.04, 0.02, 0.01],
    })


def test_multilingual_switching_and_window_branding(qapp):
    win = AutoChartingWindow(language="en")
    assert win.windowTitle() == APP_DISPLAY_TITLE
    assert win.build_button.text() == "Build Chart"

    # Switch to Chinese
    win.lang_combo.setCurrentIndex(1)
    assert win.build_button.text() == "生成图表"
    assert win.fit_button.text() == "适应窗口"

    # Switch to Vietnamese
    win.lang_combo.setCurrentIndex(2)
    assert win.build_button.text() == "Tạo biểu đồ"
    assert win.fit_button.text() == "Vừa khung hình"
    win.close()


def test_persistent_column_selection_and_spec_mode_toggle(qapp):
    win = AutoChartingWindow(language="en")
    win._set_measurements(Path("sample.xlsx"), _sample_frame(), "DH2TC")

    # Select 11AA while filtered to "11AA"
    win.numeric_search.setText("11AA")
    assert win.columns.count() == 1
    win._select_visible_columns()
    assert win.selected_columns() == ["11AA"]

    # Filter to "11AD" and also select it -> 11AA must remain selected!
    win.numeric_search.setText("11AD")
    win._select_visible_columns()
    assert win.selected_columns() == ["11AA", "11AD"]

    # Toggle Single <-> Multi Spec cleanly without hiding controls
    assert win.single_mode.isChecked()
    assert not win.single_spec_box.isHidden()
    assert win.multi_spec_box.isHidden()

    win.multi_mode.setChecked(True)
    assert win.single_spec_box.isHidden()
    assert not win.multi_spec_box.isHidden()

    win.single_mode.setChecked(True)
    assert not win.single_spec_box.isHidden()
    assert win.multi_spec_box.isHidden()
    win.close()


def test_build_multispec_fit_mode_zoom_and_fail_overlay(qapp):
    win = AutoChartingWindow(language="en")
    win._set_measurements(Path("sample.xlsx"), _sample_frame(), "DH2TC")
    win.vendor_column.setCurrentText("Vendor")
    win.facet_column.setCurrentText("Breakdown")
    win._select_visible_columns()

    win.multi_mode.setChecked(True)
    win.spec_table.setRowCount(2)
    rows = [
        ["11AA", "11AB", "0.09", "0", "-0.11"],
        ["11AD", "11AD", "0.18", "0", "-0.20"],
    ]
    for r, vals in enumerate(rows):
        for c, val in enumerate(vals):
            win.spec_table.setItem(r, c, QTableWidgetItem(val))

    win.build_charts()
    assert win.chart_view.has_chart
    assert win.chart_view.is_fit_mode
    assert win.fit_button.isChecked()
    assert win.fail_table.rowCount() == 1
    assert win.fail_table.item(0, 0).text() == "F1"
    # Vendor commonality reflects Multi-Spec failure accurately!
    assert int(win._last_summary["Fail N"].sum()) == 1
    assert int(win._last_summary["Pass N"].sum()) == 3

    # Zoom in leaves Fit mode; Fit button re-enables Fit mode cleanly
    win.chart_view.zoom_by(1.5, animated=False)
    assert not win.chart_view.is_fit_mode
    assert not win.fit_button.isChecked()
    win.chart_view.fit_to_frame(animated=False)
    assert win.chart_view.is_fit_mode
    assert win.fit_button.isChecked()

    # Selecting Fail SN keeps all Pass baseline units + selected Fail SN
    win.fail_table.selectRow(0)
    assert len(win._chart_data) == 4

    # Start over resets everything cleanly
    win.start_over()
    assert not win.chart_view.has_chart
    assert win.data is None
    win.close()

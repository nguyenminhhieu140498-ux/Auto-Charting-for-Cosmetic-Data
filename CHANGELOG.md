# Changelog

All notable changes to **Auto Charting for Cosmetic Data** are documented here.
Each update increments `APP_VERSION` in `version.py` and tags the release (`vX.Y.Z`).

## v2.5.0 — 2026-12-11
### Chart Options Popup, Complete Per-Factor Means, Hover Preview & Layout Polish
- **Unit Highlight Card Beside Fail SN:** Moved `Highlight Unit SN` out of the chart toolbar into a dedicated `UnitHighlightCard` positioned beside the `Fail SN` card in both Main App and TopSub vs FATP windows with proportional splitter sizing.
- **Chart Options Popup Dialog (No JMP Branding):** Removed the inline JMP bar and `"JMP"` labels; replaced with a `⚙ Chart Options` button opening a non-modal `ChartOptionsDialog`, giving the chart preview maximum vertical space.
- **Complete Per-Factor Mean Strip & Custom Decimals:** Displayed all X measurement point mean values without stride skipping (auto-rotating vertically for dense X axes) and added a `Mean Decimals` spinbox (`0–6`, e.g. `2 -> 0.04`, `3 -> 0.044`).
- **Header Start Over Button:** Moved the `Start Over` button to the top header bar next to the Dark/Light theme switcher in both windows.
- **Cleaner Legends:** Removed `USL`, `LSL`, and `Target` entries from chart legends (including Histogram, where inline badges are shown directly on the spec lines).
- **Fail SN + Highlight SN Coexistence:** Selecting `Fail SN` rows and `Highlight Unit SN` simultaneously now keeps and highlights both sets together in both Main App and TopSub vs FATP charts.
- **Interactive Hover Highlight & Arrow Cursor:** Hovering over any unit trajectory in `ChartPreviewView` highlights the line with a crisp overlay + floating `SN` pill and switches the cursor to `ArrowCursor`.

## v2.4.0 — 2026-12-11
### Top-Strip Per-Factor Means, Multi-SN Highlight, TopSub Fail Fix & 3D Scan Model
- **Top-Strip Per-Factor Means:** Moved all per-point mean values (Vendor Comparison, TopSub vs FATP Boxplot, and `Per Factor` Caption Box option) into a clean non-overlapping header strip above the plot with adaptive stride for dense X points.
- **Collapsible JMP Controls & Multi-SN Highlight:** Added collapse/expand toggle to `JMPChartControlsBar`, plus a scrollable checkable Unit SN list and direct comma-separated SN search/input to highlight one or multiple units simultaneously.
- **Fail SN Search & Show All / None:** Added live search/input + `Show All` and `None` buttons to the Fail SN table in both Main App and TopSub vs FATP windows.
- **TopSub vs FATP Fail Trajectory Fix:** Fixed Fail SN selection mapping (`fatp_sn_key` -> `__unit_key`) via `sn_aliases` so selecting Fail SNs in the table reliably renders their TopSub vs FATP trajectories.
- **3D Scan Flatness Model:** Upgraded `view_3d=True` in `flatness_heatmap.py` with discrete 14-band `3D Scan Rainbow` colormap, rounded chassis silhouette, Bottom Case rubber-foot markers, and hollowed-out Top Case Keyboard & Trackpad cutouts.

## v2.3.0 — 2026-12-11
### Interactive JMP Controls, Flatness Heatmap, Dark Mode & TopSub Parity
- **Vendor Breakdown Sync & Flexible Faceting:** Independent vendor/breakdown filter refresh preserving user selections across auto-map; supports row-only, column-only, and same-field breakdowns without empty cross-panels.
- **Interactive JMP Chart Preview:** Added `JMPChartControlsBar` (Y Min/Max, Major Step, Minor Ticks, Pass/Fail/Highlight colors, Caption Box stats) and click-to-highlight unit lines with dimming of other units.
- **Flatness Heatmap Mode (`flatness_heatmap.py`):** Dedicated Top Case / Bottom Case flatness heatmap workspace supporting CMM `:BEGIN/:END` raw data (UTF-16/UTF-8 `.xls`/`.txt`/`.csv`/`.xlsx`), JMP `.jrp` scripts, 2D grids, XYZ, and multi-unit tables; auto-detects Top Case (6×8 bins, preserving empty cutouts) vs Bottom Case (12×8 bins), JMP Blue-Gray-Red colormap, interactive Z-height sliders, X/Y bin controls, contours, and 3D surface view.
- **Vendor Comparison & Commonality:** Paired box plots + connected mean curves + per-point mean annotations on Vendor Comparison Chart; real field titles in Vendor Commonality summary; compact 2-column Fail Unit preview with full 3-column details in exports.
- **TopSub vs FATP Parity:** Added Fuzzy Match + threshold, fixed Vendor/Breakdown faceting, and synced all v2.3.0 enhancements.
- **UX & Polish:** Light/Dark theme switcher, `?` help badges and step-by-step Quick Start Guide, expanded Insight Raw preview (50×30 + load-more), color-coded status bar, Single Spec auto-fill, and mouse-wheel lock on field dropdowns.

## v2.2.0 — 2026-12-10
### Cross-Platform ZIP/Venv Support, Bug Fixes & Precision UI Redesign
- **Python 3.10–3.15 & pandas 3.x Wheel Fix:** Updated `requirements.txt` (`pandas>=2.2,<4`, `pytest>=8`, `Pillow>=10.0`) so Windows and macOS users on Python 3.10–3.15 install prebuilt binary wheels cleanly without C/Meson compiler errors.
- **Smart Launcher (`run_app.py`):** Added active virtual environment detection (`venv` / `conda` / `uv`), fast offline-safe dependency caching via `.auto_charting_deps.json`, macOS Homebrew/Framework Python discovery, Windows Microsoft Store stub filtering, ASCII-safe console output, and `--check`, `--reinstall`, `--upgrade`, `--isolated` flags.
- **Cross-Platform Precision Metrology Light UI:** Applied `Fusion` style with an explicit light `QPalette` immune to macOS/Windows Dark Mode bleed, native macOS/Windows typography, two-tier header + file source bar, 2-row chart toolbar, screen-clamped window sizing (`960×620` minimum for 13" laptops and Windows DPI scaling), and complete `:disabled` / focus states.
- **Bug Fixes:** Fixed `InsightHeaderDialog` column labels beyond `Z` (`AA`, `AB`, ...), `TopSubComparisonWindow.start_over()` full state reset, localized `err_map_topsub_first`, `QIntValidator` + safe parsing for max line count, Matplotlib figure cleanup on re-render/close, and `Ctrl/Cmd+O` / `Ctrl/Cmd+0` shortcuts.

## v2.1.0 — 2026-12-05
### New Capabilities & Improvements
- **Build Matrix Config Transpose & Bridging:** Added `read_build_matrix_sheet` and `map_build_matrix` to automatically transpose horizontal `Configs` Build Matrix sheets (e.g. `FATP`) and bridge the Fleet data.
- **Smart Vendor & Breakdown Field Filtering + Search:** Mapping List columns are filtered strictly to `*vendor*` fields while all Build Matrix columns remain available; added live keyword search.
- **Top Sub vs FATP Fleet Comparison Mode:** Added a dedicated comparison workspace.
- **Interactive Chart Stretch (X / Y):** Added chart stretching controls.
- **Strict Auto-Fill from Sheet Limits:** Auto-fill uses only currently selected measurement columns.
- **PowerPoint Report Export:** Added editable report generation.

## v2.0.1 — 2026-12-05
### Installer Script Fix
- Build scripts resolve and change to their own directory automatically.

## v2.0.0 — 2026-12-05
### Rebranding & Architecture
- Renamed the application and consolidated the modular codebase.
- Added centralized semantic versioning.
- Added multilingual desktop UI, interactive chart preview, chart exports, and cross-platform installer builders.

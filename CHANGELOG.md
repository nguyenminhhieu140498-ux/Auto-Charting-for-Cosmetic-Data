# Changelog

All notable changes to **Auto Charting for Cosmetic Data** are documented here.
Each update increments `APP_VERSION` in `version.py` and tags the release (`vX.Y.Z`).

## v2.1.0 — 2026-12-05
### New Capabilities & Improvements
- **Build Matrix Config Transpose & Bridging:** Added `read_build_matrix_sheet` and `map_build_matrix` to automatically transpose horizontal `Configs` Build Matrix sheets (e.g. `FATP`) and bridge them through Mapping List onto Fleet Data.
- **Smart Vendor & Breakdown Field Filtering + Search:** Mapping List columns are filtered strictly to `*vendor*` fields while all Build Matrix columns remain available; added live keyword search boxes for both Vendor field and Breakdown field.
- **Top Sub vs FATP Fleet Comparison Mode:** Added a mode launcher (`Top Sub vs FATP`) opening a dedicated comparison workspace (`topsub_comparison_window.py`) that bridges Top Case SN ↔ Mapping List ↔ FATP Unit SN (`+suffix` normalization + auto column pairing) and renders:
  1. Paired Box Plot + connected Mean curves + top 2-row Mean summary strip.
  2. Fail Unit Trajectory panels comparing Top Sub vs FATP curve shifts per failing unit.
- **Interactive Chart Stretch (X / Y):** Added horizontal (`X`) and vertical (`Y`) stretch sliders + `1:1` reset in the chart toolbar to spread dense X-axis or Y-axis labels smoothly without font distortion.
- **Strict Auto-Fill from Sheet Limits:** Fixed `auto_fill_sheet_specs` to clear old rows and populate specs strictly for the currently selected measurement columns only (also supporting Insight Raw embedded limits).
- **Redesigned Executive PDF Report:** Rebuilt `export_pdf_report` in clean A4 landscape with KPI cards, unified fonts, zebra-striped tables, red Fail highlighting, and paginated multi-page output.
- **PowerPoint Report Export (`Save PPTX…`):** Added `export_pptx_report` creating 16:9 PowerPoint decks with cover KPIs, crisp 220-DPI chart slides, and native editable Vendor Commonality / Fail SN / Stats tables for instant copy-pasting.

## v2.0.1 — 2026-12-05
### Installer Script Fix
- Fixed `build_macos.sh` and `build_windows.bat` to resolve and `cd` into their own script directory automatically, allowing execution from any working directory (e.g. dragging `build_macos.sh` into Terminal from `~`).

## v2.0.0 — 2026-12-05
### Rebranding & Architecture
- Renamed application, repository, entrypoints, guides, and installers to **Auto Charting for Cosmetic Data** (`v2.0.0`).
- Unified the previous multi-layer debug patches (`v1.4` / `v1.6` / `v1.8`) into clean modular files: `auto_charting_app.py`, `cosmetic_charts.py`, `chart_viewer.py`, `i18n.py`, `version.py`, `insight_raw_reader.py`, `deduplication_fix.py`, and `app_icon.py`.
- Added centralized semantic versioning (`version.py`) displayed in the window title, header badge, footer, reports, PPT user guide, and installer filenames.

### User Interface & Multilingual Support
- Redesigned desktop UI with modern card-based layout, clear step-by-step grouping, persistent measurement column selection across search filters, quick `All / None` filter toggles, and `(blank)` unchecked by default when valid groups exist.
- Added live multilingual switcher supporting **English**, **中文 (简体)**, and **Tiếng Việt** for the entire UI, dialogs, tables, status bar, and chart titles/axes/legends.
- Added visual row-preview dialog for **Fleet Data - Insight Raw** header row selection with automatic `SerialNumber` row detection.

### Chart Preview & Multi-Spec Improvements
- Replaced Matplotlib raster `imshow` preview with a hardware-accelerated `ChartPreviewView` (`QGraphicsView`) featuring buttery-smooth animated zoom toward cursor, trackpad pinch zoom, drag-to-pan, **Fit Frame** auto-resize mode, **100%** view, and crisp Retina downsampling.
- Rebuilt Multi-Spec line and label rendering:
  - Fixed tolerance band alignment using exact data coordinates (`fill_between`).
  - Added stepped USL/LSL vertical risers and merged contiguous equal-spec segments.
  - Added 2D collision-free pill badges with automatic staggering, edge clamping, generous Y-axis headroom, and leader lines so spec values never overlap, clip, or get obscured by curves.
  - Configured cross-platform CJK / Vietnamese / Latin font fallbacks (`axes.unicode_minus = False`) to eliminate font glitches.

### Bug Fixes (Verified on Real PE & Insight Raw Workbooks)
- Fixed `fail_sn_list` bug where LSL-only or empty spec limits marked all rows as failing.
- Fixed Multi-Spec statistics (`analyze_measurements`) and **Vendor Pass/Fail Commonality** ignoring Multi-Spec limits and reporting `Fail N = 0`.
- Fixed PE Format sheets (`DH2TC`, `IO2TC`, `BC2TC`, `TP2TC_System`) importing top `USL(mm)` / `LSL(mm)` metadata rows as fake blank-SN units; added **Auto-Fill from Sheet Limits** helper.
- Fixed `detect_key_column` / `detect_best_mapping_key` so mapping workbooks with `PAL_SN111` / `PAL_SN` automatically pick the highest-overlap serial key column.
- Fixed Pandas `PerformanceWarning` fragmentation during 100+ column mapping by switching to `pd.concat`.
- Fixed `sharey=True` cumulative Y-axis over-expansion in multi-panel facet charts.
- Fixed PDF export mutating in-app chart titles and Excel export stretching tall charts.

### Cross-Platform Installers
- Added macOS `.app` + drag-and-drop `.dmg` installer builder (`build_macos_installer.py`, `build_macos.sh`).
- Added Windows executable, Portable `.zip`, and Inno Setup `.exe` installer builder (`build_windows_installer.py`, `installer/windows_installer.iss`, `build_windows.bat`).
- Added automated GitHub Actions CI workflow (`.github/workflows/build-installers.yml`) to build & publish both macOS and Windows installers on every version tag.

## v1.8.0 (Legacy — Excel Yield Analyzer V1.8 Debug)
- Stable Pass baseline with selective Fail SN overlay, Insight Raw header-row prompt, numeric-only Target label, and macOS `.app` script.

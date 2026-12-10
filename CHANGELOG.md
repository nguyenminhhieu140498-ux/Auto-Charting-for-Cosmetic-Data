# Changelog

All notable changes to **Auto Charting for Cosmetic Data** are documented here.
Each update increments `APP_VERSION` in `version.py` and tags the release (`vX.Y.Z`).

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

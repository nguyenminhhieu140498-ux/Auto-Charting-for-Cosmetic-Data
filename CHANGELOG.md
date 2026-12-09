# Changelog

All notable changes to **Auto Charting for Cosmetic Data** are documented here.
Each update increments `APP_VERSION` in `version.py` and tags the release (`vX.Y.Z`).

## Unreleased — Distribution & Compatibility
- Fixed the source launcher so it selects an installed Python 3.10–3.15 interpreter and replaces stale virtual environments created with incompatible Python versions.
- Hardened macOS packaging: validates the Python and CPU architecture, labels DMGs as `arm64` or `x86_64`, supports Developer ID signing and optional notarization, and documents Gatekeeper behavior for unsigned builds.
- Improved the macOS build script to select Python 3.12 preferentially and recreate incompatible build environments.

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

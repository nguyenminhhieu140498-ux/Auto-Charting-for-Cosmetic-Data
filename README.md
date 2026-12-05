# Auto Charting for Cosmetic Data (v2.1.0)

**Auto Charting for Cosmetic Data** is a cross-platform desktop application (macOS & Windows) for cosmetic measurement analysis, unit-to-vendor mapping, Single/Multi-Spec charting, Vendor Pass/Fail commonality summaries, Fail SN drill-down, and Excel/PDF reporting.

## Key Features (v2.0.0)

- **Multilingual UI & Charts:** Instant live switching between **English**, **中文 (简体)**, and **Tiếng Việt**.
- **Measurement Data Templates:**
  - **Fleet Data - PE Format:** Automatic PE header recognition, automatic extraction/skipping of embedded `USL(mm)` / `LSL(mm)` rows, and one-click **Auto-Fill from Sheet Limits**.
  - **Fleet Data - Insight Raw:** Raw-cell loader with live Excel row preview and automatic `SerialNumber` header-row detection; removes metadata/blank rows using Column C cleanup.
- **Unit Mapping & Deduplication:** Smart overlap-based SN key auto-detection (e.g., `PAL_SN111` vs `PAL_SN`), optional fuzzy matching (`rapidfuzz`), and duplicate SN policies (`Keep last + NG`, `Keep last`, `Keep first`).
- **7 Engineering Chart Types:** Multi-Line Trend Chart (faceted by Vendor × Breakdown), Vendor Comparison Chart, Average Trend Chart, Box Plot by Vendor (faceted), Histogram, Scatter Plot, and Control/SPC Chart.
- **Crystal-Clear Multi-Spec Display:** Stepped tolerance lines with aligned shaded bands and collision-free pill badges for USL, LSL, and Target values — zero overlap, zero font errors, zero clipping.
- **Smooth High-DPI Chart Preview:** Animated wheel/pinch/button zoom toward cursor, drag-to-pan, **Fit Frame** auto-resize mode, and **100%** view.
- **Pass/Fail Drill-Down:** Pass units remain as a stable baseline; select one or multiple Fail SNs to overlay only those failing units on the chart.
- **Accurate Commonality & Exports:** Both Single Spec and Multi Spec drive accurate Vendor Pass/Fail Commonality, Cp/Cpk/Yield statistics, Fail SN list, high-DPI PNG, PDF report, and multi-sheet Excel export.

## Run from Source

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -v
python auto_charting_app.py
```

## Build Installers (macOS & Windows)

### macOS (`.app` + `.dmg` Installer)

```bash
./build_macos.sh
# or:
python build_macos_installer.py
```

Outputs in `dist/`:
- `dist/Auto Charting for Cosmetic Data v2.1.0.app`
- `dist/Auto-Charting-for-Cosmetic-Data-v2.1.0-macOS.dmg`

### Windows (`Setup.exe` + Portable `.zip`)

Run on Windows (install [Inno Setup 6](https://jrsoftware.org/isinfo.php) to compile the Setup `.exe`):

```bat
build_windows.bat
```

Outputs in `dist/`:
- `dist\Auto-Charting-for-Cosmetic-Data-v2.1.0-Windows-Setup.exe`
- `dist\Auto-Charting-for-Cosmetic-Data-v2.1.0-Windows-Portable.zip`

### Automated Release Builds (GitHub Actions)

Tagging and pushing a version (`git tag v2.1.0 && git push origin v2.1.0`) automatically runs tests and builds both the macOS `.dmg` and Windows `Setup.exe` + Portable `.zip` via `.github/workflows/build-installers.yml`.

## Generate PowerPoint User Guide

```bash
python generate_user_guide_ppt.py
```

Creates `Auto_Charting_for_Cosmetic_Data_v2.1.0_User_Guide.pptx`.

## Version Management

Update `APP_VERSION` in `version.py` and add an entry to `CHANGELOG.md` before each release. Window titles, footer badges, installers, reports, and the user guide automatically pick up the new version.

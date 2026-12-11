# Auto Charting for Cosmetic Data (v2.5.0)

Cross-platform desktop application (**Windows** and **macOS**) for cosmetic measurement analysis, unit-to-vendor mapping, Build Matrix bridging, multi-spec charts, Top Sub vs FATP fleet comparison, BC/TC 2D & 3D Scan Flatness Heatmap visualization, and WYSIWYG Excel / PDF / PPTX report exports.

## Key Features (v2.5.0)

- **Dedicated Chart Options Popup & Maximized Chart Canvas:** Axis limits, Pass/Fail/Highlight colors, Caption Box stats, and **Mean Decimals (`0–6`)** live in a clean non-modal **Chart Options** popup, freeing vertical space for sharper, larger charts.
- **Complete Per-Factor Mean Values:** Displays mean values for **every** X measurement point (auto-rotated when dense to prevent overlap) with configurable decimal precision (e.g., `2 -> 0.04`, `3 -> 0.044`).
- **Side-by-Side Fail SN & Highlight Unit SN Cards:** `Highlight Unit SN` sits directly beside `Fail SN` with balanced proportions; selecting both simultaneously renders both Fail and Highlighted trajectories together.
- **Interactive Line Hover Highlight & Arrow Cursor:** Moving the mouse over any unit trajectory highlights it with a floating `SN` badge and switches to an arrow cursor for accurate unit selection.
- **Quick Header Reset & Clean Legends:** `Start Over` sits right beside the Light/Dark theme toggle in the top header; `USL`, `LSL`, and `Target` are omitted from legends since they are annotated directly on the spec lines.
- **Top Sub vs FATP Fleet Comparison:** Fuzzy Match + threshold, Breakdown faceting, paired box plots, Fail Unit + Highlight trajectories, and full v2.5.0 UI parity.
- **3D Scan & 2D BC / TC Flatness Heatmap Mode:** Import CMM `:BEGIN/:END` raw data (`.xls`/`.txt`/`.csv`/`.xlsx`, including UTF-16 BOM) or JMP `.jrp` files, auto-detect Top Case (6×8 bins with hollowed-out Keyboard & Trackpad cutouts in 3D) vs Bottom Case (12×8 bins with rubber-foot markers), adjust Z Min/Max sliders interactively, and export PNG/PDF.

---

## Quick Start from GitHub ZIP (Windows & macOS — No `.app` or `.dmg` Required)

**Requirements:**
- **Python 3.10–3.15** installed (Python 3.12 recommended; Python 3.16+ is not yet supported by PySide6).
- **Internet connection on the first run only** to install packages from `requirements.txt` (all subsequent launches run offline).

### 1. Download & Extract
1. Click **Code → Download ZIP** on GitHub and extract the folder (the folder containing `run_app.py`).
2. Open **PowerShell / Command Prompt** (Windows) or **Terminal** (macOS) inside that extracted folder.

### 2. Run Directly (Automatic `.venv` Setup)

**Windows (PowerShell or Command Prompt):**
```powershell
py -3 run_app.py
```
*(If `py` is unavailable and Python is on `PATH`, use `python run_app.py`.)*

**macOS (Terminal):**
```bash
python3 run_app.py
```

On the first run, `run_app.py` automatically selects a compatible Python (3.10–3.15), creates a local `.venv` folder, installs dependencies, verifies imports, and launches the desktop app. Subsequent runs skip `pip` and start immediately (even offline).

### 3. Run Inside Your Own Virtual Environment (`venv` / `conda` / `uv`)
If you already activated a Python 3.10–3.15 virtual environment, `run_app.py` detects and reuses it without creating a nested `.venv`:

**Windows:**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python run_app.py
```

**macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
python run_app.py
```

### Launcher Options & Troubleshooting
- `python run_app.py --check` — Verify/install dependencies without opening the GUI.
- `python run_app.py --reinstall` — Force reinstalling dependencies from `requirements.txt`.
- `python run_app.py --upgrade` — Upgrade `pip` and reinstall dependencies.
- `python run_app.py --isolated` — Force using local `.venv` even when another venv is active.
- **Windows "Python was not found" (Microsoft Store alias):** Always prefer `py -3 run_app.py`, or install Python 3.12 from [python.org](https://www.python.org/downloads/windows/) with **"Add python.exe to PATH"** checked.
- **macOS `python3` missing or unsupported version:** Install Python 3.12 via [python.org](https://www.python.org/downloads/macos/) or `brew install python@3.12` (the launcher automatically checks `/opt/homebrew/bin`, `/usr/local/bin`, and `/Library/Frameworks/Python.framework`).

---

## Optional: Standalone Installers (`.app` / `.dmg` / `.exe`)

If you want to package a standalone installer that does not require Python on recipient machines:

- **macOS (`.app` & `.dmg`):**
  ```bash
  ./build_macos.sh
  ```
  Produces `dist/Auto-Charting-for-Cosmetic-Data-v2.5.0-macOS-arm64.dmg` (Apple Silicon) or `...-x86_64.dmg` (Intel). Optional signing/notarization uses `MACOS_SIGN_IDENTITY` and `MACOS_NOTARY_PROFILE`.
- **Windows (`.exe` & portable `.zip`):**
  ```bat
  build_windows.bat
  ```

---

## Running Tests

```bash
# Windows (PowerShell)
$env:QT_QPA_PLATFORM="offscreen"; .\.venv\Scripts\python.exe -m pytest -v

# macOS / Linux
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -v
```

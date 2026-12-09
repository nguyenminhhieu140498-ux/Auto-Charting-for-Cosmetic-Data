# Auto Charting for Cosmetic Data (v2.1.0)

Cross-platform desktop application (macOS and Windows) for cosmetic measurement analysis, unit-to-vendor mapping, specification charts, and report exports.

## Run from source (ZIP or checkout)

Requires Python **3.10–3.15** and an Internet connection for the first dependency installation. Python 3.12 is recommended. The launcher searches for an installed compatible Python even if the `python3` command points to an unsupported version. It creates/replaces `.venv`, installs dependencies, and starts the app:

```bash
python3 run_app.py
```

On Windows:

```powershell
py -3 run_app.py
```

If no compatible Python is installed, install Python 3.12 or 3.15 first. Python 3.16 is not currently supported by the PySide6 GUI dependency. Run from the extracted project folder containing `run_app.py`.

## macOS app and DMG

Build on a Mac with Python 3.10–3.15 (Python 3.12 recommended):

```bash
./build_macos.sh
```

The build is native to the builder's CPU architecture. It writes one of:

- `dist/Auto-Charting-for-Cosmetic-Data-v2.1.0-macOS-arm64.dmg`
- `dist/Auto-Charting-for-Cosmetic-Data-v2.1.0-macOS-x86_64.dmg`

An Apple Silicon build is for Apple Silicon Macs; an Intel build is for Intel Macs. To distribute to both architectures, build once on each CPU type and give recipients the matching DMG. The DMG contains the self-contained `.app`; recipients do not need Python or pip.

### Signing and notarization for distribution

For an app downloaded on another Mac to launch without a Gatekeeper warning, sign it with an Apple Developer ID and notarize it. Set these environment variables before building:

```bash
export MACOS_SIGN_IDENTITY="Developer ID Application: Your Name (TEAMID)"
export MACOS_NOTARY_PROFILE="your-notarytool-keychain-profile"
./build_macos.sh
```

Create and store the notarization credentials in Keychain using Apple's `xcrun notarytool store-credentials` command before the build. Keep the signing certificate and credentials private; do not commit them to the repository or include them in the ZIP. With these variables, the build submits the DMG for notarization and staples the approval ticket.

Unsigned local builds can trigger Gatekeeper when downloaded. On a Mac where you trust the source, Control-click the app and choose **Open**, then confirm the prompt. For a broadly shared release, use Developer ID signing and notarization rather than asking recipients to disable Gatekeeper.

## macOS build environment

The script selects an installed Python 3.12 first (then another supported Python 3.10–3.15), creates an isolated `.venv`, installs build dependencies, and generates the architecture-specific DMG. If you have an older `.venv` made by Python 3.16 or another unsupported interpreter, it is removed and recreated.

## Windows installers

On Windows, run `build_windows.bat`. It creates a setup executable and a portable ZIP in `dist/`.

## Tests

```bash
python -m pytest -v
```

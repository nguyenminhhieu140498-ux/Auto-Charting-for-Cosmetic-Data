"""Build a macOS .app bundle and drag-and-drop .dmg installer.

Run from the repository root on macOS:
    python3 build_macos_installer.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from app_icon import ensure_app_icons
from version import APP_BUNDLE_ID, APP_DISPLAY_TITLE, APP_SLUG, APP_VERSION, APP_VERSION_TAG

ENTRYPOINT = "auto_charting_app.py"

EXCLUDED_MODULES = [
    "PySide6.QtWebEngine",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.QtPdf",
    "PySide6.QtPdfWidgets",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.Qt3DInput",
    "PySide6.Qt3DLogic",
    "PySide6.Qt3DExtras",
    "PySide6.QtQuick",
    "PySide6.QtQuickWidgets",
    "PySide6.QtQml",
    "PySide6.QtMultimedia",
    "PySide6.QtMultimediaWidgets",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
    "PySide6.QtSensors",
    "PySide6.QtPositioning",
    "PySide6.QtBluetooth",
    "PySide6.QtNfc",
    "PySide6.QtRemoteObjects",
    "PySide6.QtWebSockets",
    "PySide6.QtWebChannel",
    "PySide6.QtSql",
    "PySide6.QtTest",
    "tkinter",
    "pytest",
]


def run(command: list[str], env: dict[str, str] | None = None) -> None:
    print("+", " ".join(command))
    subprocess.run(command, check=True, env=env)


def create_dmg(app_bundle: Path, dmg_path: Path) -> None:
    """Package the .app bundle with an Applications shortcut into a compressed DMG."""
    if dmg_path.exists():
        dmg_path.unlink()
    with tempfile.TemporaryDirectory(prefix="cosmetic_dmg_") as tmp:
        stage = Path(tmp) / APP_DISPLAY_TITLE
        stage.mkdir(parents=True, exist_ok=True)
        shutil.copytree(app_bundle, stage / app_bundle.name, symlinks=True)
        (stage / "Applications").symlink_to("/Applications")
        run([
            "hdiutil",
            "create",
            "-volname",
            APP_DISPLAY_TITLE,
            "-srcfolder",
            str(stage),
            "-ov",
            "-format",
            "UDZO",
            str(dmg_path),
        ])


def main() -> int:
    if sys.platform != "darwin":
        print("This build script creates a macOS .app bundle and .dmg installer.", file=sys.stderr)
        return 2

    root = Path(__file__).resolve().parent
    entrypoint = root / ENTRYPOINT
    if not entrypoint.exists():
        print(f"Missing entrypoint: {entrypoint}", file=sys.stderr)
        return 2

    icons = ensure_app_icons(root / "assets")
    python = sys.executable

    command = [
        python,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        APP_DISPLAY_TITLE,
        "--icon",
        str(icons["icns"]),
        "--osx-bundle-identifier",
        APP_BUNDLE_ID,
        "--add-data",
        f"{root / 'assets'}:assets",
        "--hidden-import",
        "matplotlib.backends.backend_agg",
        "--hidden-import",
        "matplotlib.backends.backend_pdf",
        "--hidden-import",
        "openpyxl",
        "--hidden-import",
        "rapidfuzz",
        "--hidden-import",
        "pptx",
        "--collect-data",
        "pptx",
    ]
    for mod in EXCLUDED_MODULES:
        command.extend(["--exclude-module", mod])
    command.append(str(entrypoint))

    pyi_cache = root / "build" / ".pyinstaller_cache"
    pyi_cache.mkdir(parents=True, exist_ok=True)
    build_env = {**os.environ, "PYINSTALLER_CONFIG_DIR": str(pyi_cache)}
    run(command, env=build_env)

    app_bundle = root / "dist" / f"{APP_DISPLAY_TITLE}.app"
    if not app_bundle.exists():
        print("PyInstaller completed, but the expected .app bundle was not found.", file=sys.stderr)
        return 1

    # Update Info.plist version keys cleanly
    plist = app_bundle / "Contents" / "Info.plist"
    if plist.exists() and shutil.which("plutil"):
        subprocess.run(["plutil", "-replace", "CFBundleShortVersionString", "-string", APP_VERSION, str(plist)], check=False)
        subprocess.run(["plutil", "-replace", "CFBundleVersion", "-string", APP_VERSION, str(plist)], check=False)

    dmg_path = root / "dist" / f"{APP_SLUG}-{APP_VERSION_TAG}-macOS.dmg"
    if shutil.which("hdiutil"):
        create_dmg(app_bundle, dmg_path)
        print(f"\nCreated macOS App: {app_bundle}")
        print(f"Created macOS Installer DMG: {dmg_path}")
    else:
        print(f"\nCreated macOS App: {app_bundle} (hdiutil unavailable; skipped .dmg)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

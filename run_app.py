"""Create a compatible isolated environment and launch the desktop app.

Run from the extracted project directory with Python 3.10–3.15:
    python3 run_app.py
If the system Python is newer/older, the launcher looks for another supported
Python installation (for example python3.12) before creating the virtualenv.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
APP = ROOT / "auto_charting_app.py"
REQUIREMENTS = ROOT / "requirements.txt"
VENV_DIR = ROOT / ".venv"
MIN_PYTHON = (3, 10)
MAX_PYTHON = (3, 16)  # exclusive; PySide6 currently does not support 3.16


def python_version(command: list[str]) -> tuple[int, int] | None:
    """Return the interpreter's major/minor version, or None if unusable."""
    try:
        result = subprocess.run(
            command + ["-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        major, minor = result.stdout.strip().split(".", maxsplit=1)
        return int(major), int(minor)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def is_supported(version: tuple[int, int] | None) -> bool:
    return version is not None and MIN_PYTHON <= version < MAX_PYTHON


def find_supported_python() -> list[str] | None:
    """Prefer the Python running this launcher, then search installed versions."""
    candidates: list[list[str]] = [[sys.executable]]
    versions = ("3.15", "3.14", "3.13", "3.12", "3.11", "3.10")
    for version in versions:
        for name in (f"python{version}", f"python{version.replace('.', '')}"):
            path = shutil.which(name)
            if path:
                candidates.append([path])

    # Windows commonly exposes versioned Python through the Python Launcher.
    if os.name == "nt":
        launcher = shutil.which("py")
        if launcher:
            candidates.extend([[launcher, f"-3.{minor}"] for minor in (15, 14, 13, 12, 11, 10)])

    seen: set[tuple[str, ...]] = set()
    for candidate in candidates:
        key = tuple(candidate)
        if key in seen:
            continue
        seen.add(key)
        if is_supported(python_version(candidate)):
            return candidate
    return None


def venv_python() -> Path:
    return VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def main() -> int:
    if not APP.is_file() or not REQUIREMENTS.is_file():
        print(
            "Could not find app files. Extract the project ZIP and run this script "
            "from the folder containing run_app.py.",
            file=sys.stderr,
        )
        return 2

    base_python = find_supported_python()
    if base_python is None:
        print(
            "This app requires Python 3.10–3.15 because its Qt dependency does not "
            "support Python 3.16 yet. Install Python 3.12 (recommended) or 3.15, "
            "then run this command again. The launcher checks versioned Python "
            "installations automatically.",
            file=sys.stderr,
        )
        return 2

    python = venv_python()
    existing_version = python_version([str(python)]) if python.is_file() else None
    if not is_supported(existing_version):
        if VENV_DIR.exists():
            print("Replacing the existing virtual environment with a compatible Python…")
            shutil.rmtree(VENV_DIR)
        print(f"Creating an isolated environment with Python {'.'.join(map(str, python_version(base_python)))}…")
        try:
            subprocess.run(base_python + ["-m", "venv", str(VENV_DIR)], cwd=ROOT, check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"Could not create the virtual environment: {exc}", file=sys.stderr)
            return 1

    print("Installing/checking app dependencies (first run requires Internet)…")
    try:
        subprocess.run([str(python), "-m", "pip", "install", "--upgrade", "pip"], cwd=ROOT, check=True)
        subprocess.run([str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS)], cwd=ROOT, check=True)
        print("Starting Auto Charting for Cosmetic Data…")
        return subprocess.run([str(python), str(APP)], cwd=ROOT, check=False).returncode
    except subprocess.CalledProcessError as exc:
        print(
            "Dependency installation failed. Confirm you have Internet access, "
            "then rerun this command. Python 3.12 is recommended.",
            file=sys.stderr,
        )
        return exc.returncode or 1
    except OSError as exc:
        print(f"Could not start the app: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

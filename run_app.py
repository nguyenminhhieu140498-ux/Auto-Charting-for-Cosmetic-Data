"""Create an isolated environment and launch the desktop app.

Run with Python 3.10 or newer:
    python run_app.py
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
APP = ROOT / "auto_charting_app.py"
REQUIREMENTS = ROOT / "requirements.txt"
VENV_DIR = ROOT / ".venv"


def main() -> int:
    if sys.version_info < (3, 10):
        print(
            f"Python 3.10 or newer is required (you have {sys.version.split()[0]}).\n"
            "Install a supported Python version, then run this script again.",
            file=sys.stderr,
        )
        return 2

    if not APP.is_file() or not REQUIREMENTS.is_file():
        print(
            "Could not find auto_charting_app.py or requirements.txt. "
            "Run this script from the extracted project folder.",
            file=sys.stderr,
        )
        return 2

    if os.name == "nt":
        python = VENV_DIR / "Scripts" / "python.exe"
    else:
        python = VENV_DIR / "bin" / "python"

    if not python.is_file():
        print("Creating the app's isolated Python environment…")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)

    print("Installing/checking app dependencies (first run may take a few minutes)…")
    try:
        subprocess.run(
            [str(python), "-m", "pip", "install", "--upgrade", "pip"],
            cwd=ROOT,
            check=True,
        )
        subprocess.run(
            [str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS)],
            cwd=ROOT,
            check=True,
        )
        print("Starting Auto Charting for Cosmetic Data…")
        return subprocess.run([str(python), str(APP)], cwd=ROOT, check=False).returncode
    except subprocess.CalledProcessError as exc:
        print(
            "Setup failed. Check your internet connection and confirm that Python 3.10+ "
            "is installed, then run this command again.",
            file=sys.stderr,
        )
        return exc.returncode or 1
    except OSError as exc:
        print(f"Could not start the app: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

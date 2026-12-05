#!/usr/bin/env bash
set -euo pipefail
echo "=== Building Auto Charting for Cosmetic Data (macOS .app + .dmg) ==="
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r build_requirements.txt
python build_macos_installer.py
echo "Done! Check the dist/ folder for .app and .dmg."

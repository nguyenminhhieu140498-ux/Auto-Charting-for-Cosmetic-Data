#!/usr/bin/env bash
set -euo pipefail

# Always run relative to the repository folder containing this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building Auto Charting for Cosmetic Data (macOS .app + .dmg) ==="
echo "Working directory: $SCRIPT_DIR"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r build_requirements.txt
python build_macos_installer.py
echo "Done! Check $SCRIPT_DIR/dist/ for .app and .dmg."

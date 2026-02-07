#!/usr/bin/env bash
# Setup virtual environment for codebase-to-e2e-test-cases skill scripts.
# Supports macOS and Linux. For Windows, see SKILL.md Phase 1 instructions.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
REQ_FILE="$SCRIPT_DIR/requirements.txt"

# ── Check Python availability ──
PYTHON=""
if command -v python3 &>/dev/null; then
    PYTHON=python3
elif command -v python &>/dev/null; then
    PYTHON=python
fi

if [ -z "$PYTHON" ]; then
    echo "ERROR: Python is not installed."
    echo ""
    echo "Install Python 3.8+ from: https://www.python.org/downloads/"
    echo "  macOS:  brew install python3"
    echo "  Ubuntu: sudo apt install python3 python3-venv"
    echo "  Fedora: sudo dnf install python3"
    exit 1
fi

# ── Check Python version (3.8+) ──
MAJOR=$($PYTHON -c 'import sys; print(sys.version_info.major)')
MINOR=$($PYTHON -c 'import sys; print(sys.version_info.minor)')
VERSION="$MAJOR.$MINOR"

if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 8 ]; }; then
    echo "ERROR: Python 3.8+ required, found Python $VERSION"
    exit 1
fi

echo "Python $VERSION found ($PYTHON)"

# ── Create virtual environment ──
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment at $VENV_DIR ..."
    $PYTHON -m venv "$VENV_DIR"
else
    echo "Virtual environment already exists at $VENV_DIR"
fi

# ── Activate and install dependencies ──
source "$VENV_DIR/bin/activate"
echo "Installing dependencies from $REQ_FILE ..."
pip install --upgrade pip -q
pip install -r "$REQ_FILE" -q

echo ""
echo "Setup complete."
echo "  Activate:  source $VENV_DIR/bin/activate"
echo "  Run tests: python scripts/test_tc_scripts.py"

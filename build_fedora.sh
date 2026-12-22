#!/bin/bash
set -e

echo "==== Fedora 'Linux PPKG' installer ===="

echo "=== Installing Dependencies ==="
sudo dnf install python3 python3-pip python3-virtualenv binutils

echo "=== Create Venv Environement for Python ==="
python -m venv .build_venv
source .build_venv/bin/activate

echo "=== Installing Python packages ==="
pip install --upgrade pip
pip install pyinstaller requests

echo "=== Compiling LPPKG ==="
pyinstaller --onefile --name "lppkg" --paths . ./src/main.py

deactivate
rm -rf .build_venv

echo "=== Finished! The executable is located at dist/lppkg ==="

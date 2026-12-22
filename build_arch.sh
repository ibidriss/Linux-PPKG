#!/bin/bash
set -e

echo "==== ArchLinux 'Linux PPKG' installer ===="*

echo "=== Installing Dependencies ==="
sudo pacman -Sy --noconfirm --needed python python-pip python-virtualenv binutils

echo "=== Create Venv Environement for Python ==="
python -m venv .build_venv
source .build_venv/bin/activate

echo "=== Installing Python packages ==="
pip install --upgrade pip
pip install pyinstaller requests

echo "=== Compiling LPPKG ==="
pyinstaller "./src/main.py" --onefile --name "lppkg"

deactivate
rm -rf .build_venv

echo "=== Finished! The executable is located at dist/lppkg ==="

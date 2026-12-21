#!/bin/bash
set -e

echo "=== Installing Dependencies ==="
sudo pacman -Sy --noconfirm --needed python python-pyinstaller python-requests

echo "=== Compiling LPPKG ==="
pyinstaller "./src/main.py" --onefile --name "lppkg"

echo "=== Finished! The executable is located at dist/lppkg ==="

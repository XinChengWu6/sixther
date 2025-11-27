#!/usr/bin/env bash
set -euo pipefail

# Build a standalone executable for the fireworks animation.

if ! command -v pyinstaller &>/dev/null; then
  echo "pyinstaller is not installed. Install it with:\n  pip install pyinstaller" >&2
  exit 1
fi

pyinstaller --onefile --windowed --name smooth_fireworks fireworks.py

echo "\nBuild complete. You can run the binary from dist/smooth_fireworks".

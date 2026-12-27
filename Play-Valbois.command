#!/bin/bash
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
project="$(cat "$dir/project-id.txt")"
base="$HOME/Library/Application Support/Triforge"
exec /Applications/Triforge.app/Contents/Resources/Triforge/Triforge --profile "$base/Profiles/emberburrow-valbois" --assets "$base/LauncherData/roms/$project/zelda3_assets.dat"

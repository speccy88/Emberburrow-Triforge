#!/bin/bash
# Check the authored data and compile the release module. Native tests use their own profiles.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
if [[ "$#" -gt 1 ]] || [[ -n "${1:-}" && "${1:-}" != "--native" && "${1:-}" != "--rebuild" ]]; then
    printf '%s\n' 'scripts/check.sh [--native | --rebuild]' >&2
    exit 2
fi
python3 tools/validate.py data
VALBOIS_DATA=data python3 -m unittest discover -s tests
dotnet build mod/Valbois.csproj -c Release --nologo
if [[ "${1:-}" == "--rebuild" ]]; then
    candidate="$(mktemp -d "$PWD/.work/rebuilt.XXXXXXXX")"
    python3 build_project.py --out "$candidate"
    diff -qr data "$candidate"
    printf 'Reproduction identique dans %s\n' "$candidate"
fi
if [[ "${1:-}" == "--native" ]]; then
    label="check-$(date +%Y%m%d-%H%M%S)-$$"
    python3 tools/replay.py "$label" --title --shots 815,1049,50398,51811
    python3 tools/sideplay.py "$label-shops" "$label" shops
    python3 tools/sideplay.py "$label-echoes" "$label-shops" echoes
    printf 'Contrôles terminés dans .work/runs/%s et ses suites\n' "$label"
fi

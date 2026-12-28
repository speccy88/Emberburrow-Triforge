#!/bin/bash
# Build in isolation, verify both downloads and optionally play through a clean install.
set -euo pipefail
if [[ "$#" -lt 1 || "$#" -gt 2 || ( "$#" -eq 2 && "$2" != "--play" && "$2" != "--play-en" ) ]]; then
    printf '%s\n' "scripts/check-release.sh DOWNLOAD_DIRECTORY [--play | --play-en]" >&2
    exit 2
fi
folder="$1"
[[ "$folder" == /* ]] || folder="$PWD/$folder"
cd "$(dirname "$0")/.."
source scripts/env.sh
build="$(mktemp -d "$PWD/.work/reproduction.XXXXXXXX")"
dotnet build mod/Valbois.csproj -c Release --nologo --output "$build"
if [[ "$#" -eq 2 ]]; then
    language=fr
    if [[ "$2" == "--play-en" ]]; then language=en; fi
    python3 tools/release_play.py "$folder" "$build/Valbois.dll" --lang "$language"
else
    python3 tools/verify_release.py "$folder" --compiled "$build/Valbois.dll"
fi

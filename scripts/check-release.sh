#!/bin/bash
# Reproduce the beta.1 build metadata only in a separate verification directory.
# The source for this build is the beta.1 tag. The SDK had stamped the previous
# HEAD into the original working-tree build before the audio commit was recorded.
set -euo pipefail
if [[ "$#" -lt 1 || "$#" -gt 2 || ( "$#" -eq 2 && "$2" != "--play" && "$2" != "--play-en" ) ]]; then
    printf '%s\n' "scripts/check-release.sh PATH_TO_BETA_1_ZIP [--play | --play-en]" >&2
    exit 2
fi
zip="$1"
[[ "$zip" == /* ]] || zip="$PWD/$zip"
cd "$(dirname "$0")/.."
source scripts/env.sh
build="$(mktemp -d "$PWD/.work/reproduction.XXXXXXXX")"
dotnet build mod/Valbois.csproj -c Release --nologo --output "$build" \
    -p:IncludeSourceRevisionInInformationalVersion=false \
    -p:InformationalVersion='1.0.0+c4a25c1fc348e630913be440a3036e395e64b61c'
if [[ "$#" -eq 2 ]]; then
    language=fr
    if [[ "$2" == "--play-en" ]]; then language=en; fi
    python3 tools/release_play.py "$zip" "$build/Valbois.dll" --lang "$language"
else
    python3 tools/verify_release.py "$zip" --compiled "$build/Valbois.dll"
fi

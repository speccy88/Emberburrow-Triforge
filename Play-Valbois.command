#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/scripts/local.sh"
if [[ "${1:-}" == --check ]]; then printf '%s\n' 'Les quatre lanternes · profil et module disponibles'; exit 0; fi
exec "$triforge/Triforge" --profile "$profile" --assets "$assets"

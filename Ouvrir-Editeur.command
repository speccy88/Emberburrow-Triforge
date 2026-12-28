#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/scripts/local.sh"
[[ -x "$triforge/Editor/TriforgeEditor" ]] || valbois_error "Éditeur Triforge introuvable."
if [[ "${1:-}" == --check ]]; then printf '%s\n' 'Éditeur · projet Les quatre lanternes disponible'; exit 0; fi
exec "$triforge/Editor/TriforgeEditor" --launcher --assets "$assets" --name 'Emberburrow - Les quatre lanternes' --id "$identifier"

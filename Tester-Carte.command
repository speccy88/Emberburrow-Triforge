#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/scripts/local.sh"
exec /usr/bin/python3 "$workspace/tools/preview.py" "$@"

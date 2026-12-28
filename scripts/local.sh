# Shared by the two double-click launchers. Resolve the independent game only.
set -euo pipefail
workspace="$(cd "$(dirname "$0")" && pwd)"
triforge="/Applications/Triforge.app/Contents/Resources/Triforge"
support="$HOME/Library/Application Support/Triforge"
profile="$support/Profiles/emberburrow-quatre-lanternes"

valbois_error() {
  printf '%s\n' "$1" >&2
  exit 1
}
[[ -f "$workspace/local-project-id.txt" ]] || valbois_error "Installation de Valbois absente. Consulte README.md."
identifier="$(cat "$workspace/local-project-id.txt")"
[[ "$identifier" =~ ^[A-F0-9]{40}$ ]] || valbois_error "Identifiant de projet invalide."
folder="$support/LauncherData/roms/$identifier"
assets="$folder/zelda3_assets.dat"
[[ -x "$triforge/Triforge" ]] || valbois_error "Triforge.app est introuvable."
[[ -s "$assets" && -s "$folder/zelda3_database/valbois.json" && -s "$profile/profile.json" ]] || valbois_error "Rebranche SSD2TB et vérifie les liens de l’installation."
[[ -s "$profile/Mods/Valbois/Valbois.dll" ]] || valbois_error "Réactive Valbois dans les mods du profil Les quatre lanternes."
cd "$workspace"

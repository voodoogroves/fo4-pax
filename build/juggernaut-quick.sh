#!/usr/bin/env bash
# Quick Juggernaut rebuild: the models and the plugin, then install. For when only Juggernaut changed; build.sh calls this with --models-only for the rest.
# Needs a finished build.sh run first (the T-51 and the sentry bot's parts sit in ~/Games/pax-build/extracted).
# Usage: build/juggernaut-quick.sh [--no-install | --models-only]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
MODS="$OUT/extracted/meshes/actors/powerarmor/characterassets/mods"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
from() {  # folder under work, file names: unpacked once, straight from the game's meshes
	local dir="$REPO/work/$1" need=()
	shift
	for f in "$@"; do [ -f "$dir/$f" ] || need+=("$f"); done
	[ ${#need[@]} -eq 0 ] && return
	mkdir -p "$dir"
	(cd "$dir" && "$BAUNPACK" "$DATA/Fallout4 - Meshes.ba2" -- "${need[@]}" > /dev/null)
	for f in "${need[@]}"; do [ -f "$dir/$f" ] || { echo "FAIL: $f is not in the game's meshes" >&2; exit 1; }; done
}
from juggernaut/src meshes/setdressing/tank/tank.nif meshes/actors/libertyprime/hatch/libertyprimehatch01.nif
from cars meshes/actors/robot/parts/sentry{left,right}shoulderclustergrenadelauncher.nif
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/models/writejuggernaut.py" "$MODS" "$NEW" > "$NEW/log" 2>&1 || { tail -5 "$NEW/log" >&2; exit 1; }
for pair in larm:LeftArm rarm:RightArm; do cp "$MODS/pa_t51_${pair%%:*}_1st.nif" "$NEW/Juggernaut${pair##*:}_1st.nif"; done      # first person: the plain T-51's arms for now
[ "${1:-}" = "--models-only" ] || python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp" > /dev/null
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/Armor"
cp "$NEW"/Juggernaut*.nif "$MOD/Meshes/PAX/Armor/"
[ "${1:-}" = "--models-only" ] && { echo "Juggernaut's models are in $MOD"; exit 0; }
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

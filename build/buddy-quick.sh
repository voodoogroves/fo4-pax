#!/usr/bin/env bash
# Quick buddy rebuild: the models, the paint and the plugin, then install. For when only the buddy suit changed; build.sh calls this with --models-only for the rest.
# Needs a finished build.sh run first (the Raider armor and the Nuka-Girl helmet's glass sit in ~/Games/pax-build/extracted).
# Usage: build/buddy-quick.sh [--no-install | --models-only | --records]      --records: plugin only
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MAIN="${REPO%%/work/wt-*}"                                     # a worktree has no work/ of its own
SRC="$MAIN/work/buddy/src"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
from() {  # folder, archive, then name patterns
	local to="$1" archive="$DATA/$2"
	shift 2
	mkdir -p "$to"
	(cd "$to" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
if [ ! -f "$SRC/.sources" ]; then                             # unpacked once
	from "$SRC" "Fallout4 - Meshes.ba2" meshes/actors/robot/parts/ meshes/actors/protectron/protectron.nif meshes/setdressing/vehicles/tractor/tractor01.nif \
		meshes/vehicles/automotive/fusionflea01.nif meshes/actors/character/characterassets/basemalehead.nif
	from "$SRC" "DLCRobot - Main.ba2" meshes/actors/dlc01/robot/parts/protectron/ meshes/dlc01/armor/roboarmor/roboarmoreyebothelmet.nif
	from "$SRC" "Fallout4 - Materials.ba2" materials/actors/createabot/ materials/actors/protectron/ materials/actors/powerarmor/ materials/setdressing/vehicles/ materials/vehicles/automotive/
	for a in "$DATA/Fallout4 - Textures"*.ba2; do
		from "$SRC" "$(basename "$a")" textures/actors/protectron/ textures/actors/powerarmor/raider textures/actors/powerarmor/paframe textures/setdressing/vehicles/ textures/vehicles/automotive/fusionflea
	done
	[ -f "$SRC/meshes/basemalehead.nif" ] || cp "$SRC/meshes/actors/character/characterassets/basemalehead.nif" "$SRC/meshes/"
	touch "$SRC/.sources"
fi
[ -f "$MAIN/work/kaiju/src/meshes/setdressing/tires/tire01.nif" ] || from "$MAIN/work/kaiju/src" "Fallout4 - Meshes.ba2" meshes/setdressing/tires/
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
mkdir -p "$NEW/mod"
JOBS=()
run() {  # name, command: in the background, its words in a log
	local name="$1"
	shift
	"$@" > "$NEW/$name.log" 2>&1 &
	JOBS+=("$!:$name")
}
[ "${1:-}" = "--records" ] || run models python3 -I "$REPO/models/writebuddy.py" "$OUT/extracted" "$NEW/mod"
[ "${1:-}" = "--models-only" ] || run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD"
cp -r "$NEW/mod/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "The buddy suit's models are in $MOD"; exit 0; }
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

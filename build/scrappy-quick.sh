#!/usr/bin/env bash
# Quick Scrappy Raider rebuild: his paint, the eight models, the torso's script and the plugin, then install. For when only Scrappy changed; build.sh calls
# this with --models-only for the rest. Needs a finished build.sh run first: writeleg.py's models sit in ~/Games/pax-build/scrappy-base, and
# writescrappylook.py makes the second look from them. After a change to writeleg.py, run build.sh.
# Usage: build/scrappy-quick.sh [--no-install | --models-only]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
SRC="$REPO/work/scrappy/src"
from() {  # archive, then name patterns; prints nothing, a missing file shows up in the writers
	local archive="$DATA/$1"
	shift
	(cd "$SRC" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
if [ ! -f "$SRC/.unpacked" ]; then                         # once
	mkdir -p "$SRC"
	from "Fallout4 - Meshes.ba2" ammo/shotgunshell/shotgunshellammo
	from "DLCNukaWorld - Main.ba2" operators_lightarmor_legleft_go.nif
	from "Fallout4 - Materials.ba2" materials/weapons/combatshotgun/ materials/weapons/shotgun/ materials/setdressing/trafficlights01.bgsm
	from "ccFRSFO4001-HandmadeShotgun - Main.ba2" materials/weapons/handmadeshotgun/
	for archive in "$DATA"/Fallout4\ -\ Textures*.ba2 "$DATA/ccFRSFO4001-HandmadeShotgun - Textures.ba2"; do
		from "$(basename "$archive")" textures/weapons/combatshotgun/ textures/weapons/shotgun/ textures/weapons/handmadeshotgun/ \
			textures/setdressing/trafficlights/trafficlight01_d || true
	done
	touch "$SRC/.unpacked"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
JOBS=()
run() {  # name, command: in the background, its words in a log
	local name="$1"
	shift
	"$@" > "$NEW/$name.log" 2>&1 &
	JOBS+=("$!:$name")
}
run paint python3 -I "$REPO/models/makescrappy.py" "$SRC" "$OUT/extracted/textures/actors/powerarmor/pa_palette_d.dds" "$NEW/mod"
run models python3 -I "$REPO/models/writescrappylook.py" "$OUT/scrappy-base" "$OUT/extracted" "$SRC" "$NEW"
if [ "${1:-}" != "--models-only" ]; then
	run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
	run script "$REPO/build/compile.sh" PAX:TorsoVolley
fi
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/Armor" "$MOD/Scripts/PAX"
cp "$NEW"/Scrappy*.nif "$MOD/Meshes/PAX/Armor/"
cp -r "$NEW/mod/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "Scrappy's models are in $MOD"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/TorsoVolley.pex" "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

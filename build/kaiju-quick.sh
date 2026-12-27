#!/usr/bin/env bash
# Quick Kaiju rebuild: the paint, the models, the script and the plugin, then install. For when only Kaiju changed; build.sh calls this with --models-only for the rest.
# Needs a finished build.sh run first (the T-45 sits in ~/Games/pax-build/extracted, his horns in work/whisperer).
# Usage: build/kaiju-quick.sh [--no-install | --models-only | --records]      --records: plugin and script only, seconds instead of a minute or two
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${REPO%%/work/wt-*}/work/kaiju/src"                      # where models/mockup_kaiju.py reads: a worktree has no work/ of its own
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
from() {  # archive, then name patterns: into his sources
	local archive="$DATA/$1"
	shift
	(cd "$SRC" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
if [ ! -f "$SRC/.sources" ]; then                             # unpacked once
	mkdir -p "$SRC"
	from "DLCRobot - Main.ba2" meshes/actors/dlc01/robot/parts/assaultron/ meshes/actors/dlc01/robot/parts/sentrybot/ materials/actors/robot/wastelandrobotkit.bgsm
	from "DLCRobot - Textures.ba2" textures/actors/sentrybot/wastelandrobotkit_
	from "DLCCoast - Main.ba2" meshes/dlc03/armor/trappera/ materials/dlc03/armor/trappera/
	from "DLCNukaWorld - Main.ba2" materials/actors/dlc04/brahmiluff/brahmiluffhorns.bgsm
	from "Fallout4 - Meshes.ba2" meshes/actors/robot/characterassets/skeleton meshes/actors/createabot/characterassets/skeleton meshes/setdressing/tires/ \
		meshes/weapons/handmade/barrels/piperifle meshes/weapons/handmade/magazines/piperifledrummag.nif meshes/weapons/handmade/recievers/piperifle.nif
	from "Fallout4 - Materials.ba2" materials/actors/powerarmor/t45 materials/actors/powerarmor/paframe01 materials/weapons/handmade/piperifle/
	for a in "$DATA/Fallout4 - Textures"*.ba2; do
		from "$(basename "$a")" textures/actors/powerarmor/t45{arm,body,helmet,leg}01_ textures/actors/powerarmor/pa_palette_d.dds
	done
	for f in textures/actors/powerarmor/t45body01_d.dds textures/actors/sentrybot/wastelandrobotkit_s.dds meshes/setdressing/tires/tire01.nif; do
		[ -f "$SRC/$f" ] || { echo "FAIL: $f is in none of the archives" >&2; exit 1; }
	done
	touch "$SRC/.sources"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
# the parts do not need each other: made side by side
JOBS=()
run() {  # name, command: in the background, its words in a log
	local name="$1"
	shift
	"$@" > "$NEW/$name.log" 2>&1 &
	JOBS+=("$!:$name")
}
mkdir -p "$NEW/mod/Meshes/PAX/Armor"
if [ "${1:-}" != "--records" ]; then
	run models python3 -I "$REPO/models/writekaiju.py" "$OUT/extracted/meshes/actors/powerarmor/characterassets/mods" "$NEW/mod/Meshes/PAX/Armor"
	run paint python3 -I "$REPO/models/makekaiju.py" "$SRC" "$NEW/mod"
fi
if [ "${1:-}" != "--models-only" ]; then
	run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
	run script "$REPO/build/compile.sh" PAX:KaijuGuns
fi
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/Armor"
cp -r "$NEW/mod/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "Kaiju's models are in $MOD"; exit 0; }
mkdir -p "$MOD/Scripts/PAX"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/KaijuGuns.pex" "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

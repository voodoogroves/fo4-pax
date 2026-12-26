#!/usr/bin/env bash
# Quick Juggernaut rebuild: the paint, the models, the scripts and the plugin, then install. For when only Juggernaut changed; build.sh calls this with --models-only for the rest.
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
from juggernaut/src meshes/setdressing/tank/tank.nif meshes/actors/libertyprime/hatch/libertyprimehatch01.nif meshes/effects/mirelurkkingexplosion.nif meshes/effects/smokestacksmall.nif
from cars meshes/actors/robot/parts/sentry{left,right}shoulderclustergrenadelauncher.nif
# the paint's sources: each file from whichever archive has it, unpacked once
PAINT="$REPO/work/juggernaut/paint"
ROBOT="$DATA/DLCRobot - "
paint_from() {  # file, archives
	local f="$1" a
	shift
	[ -f "$PAINT/$f" ] && return
	mkdir -p "$PAINT"
	for a in "$@"; do (cd "$PAINT" && "$BAUNPACK" "$a" -- "$f" > /dev/null 2>&1) || true; [ -f "$PAINT/$f" ] && return; done
	echo "FAIL: $f is in none of the archives" >&2
	exit 1
}
for f in actors/powerarmor/t51{arm,armg,body,helmet,leg}01 actors/robot/sentry/sentry{head,torsoarmor,torso,legarmor,arms,shoulderlauncher} setdressing/tank/tank1; do
	paint_from "materials/$f.bgsm" "$DATA/Fallout4 - Materials.ba2"
done
for f in actors/powerarmor/{pa_palette,pat51_palette,t51body01} actors/sentrybot/{sentryhead,sentrytorso,sentrylegarmor,sentryarms,shoulderlauncher} setdressing/tank/tank1; do
	paint_from "textures/${f}_d.dds" "$DATA/Fallout4 - Textures"*.ba2
done
for f in robosentryhelmet roboarmorassaultronhelm roboneckcuff; do
	paint_from "materials/dlc01/armor/roboarmor/$f.bgsm" "${ROBOT}Main.ba2"
	paint_from "textures/dlc01/armor/roboarmor/${f}_d.dds" "${ROBOT}Textures.ba2"
done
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
run models python3 -I "$REPO/models/writejuggernaut.py" "$MODS" "$NEW"
run burst python3 -I "$REPO/models/writeburst.py" "$REPO/work/juggernaut/src/meshes/effects/mirelurkkingexplosion.nif" "$NEW/JuggernautRam.nif"
run smoke python3 -I "$REPO/models/writesmoke.py" "$REPO/work/juggernaut/src/meshes/effects/smokestacksmall.nif" "$NEW/JuggernautSmoke.nif"
run paint python3 -I "$REPO/models/makejuggernaut.py" "$PAINT" "$NEW/paint"
if [ "${1:-}" != "--models-only" ]; then
	run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
	run script "$REPO/build/compile.sh" PAX:RamPlate PAX:Countermeasures PAX:ReturnFire PAX:ReturnFireHit PAX:SmokePuff
fi
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/"{Armor,Effects}
mv "$NEW"/Juggernaut{Ram,Smoke}.nif "$MOD/Meshes/PAX/Effects/"
cp "$NEW"/Juggernaut*.nif "$MOD/Meshes/PAX/Armor/"
cp -r "$NEW/paint/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "Juggernaut's models are in $MOD"; exit 0; }
mkdir -p "$MOD/Scripts/PAX"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{RamPlate,Countermeasures,ReturnFire,ReturnFireHit,SmokePuff}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

#!/usr/bin/env bash
# Quick Sapper rebuild: the six models, the two scripts and the plugin, then install. For when only Sapper changed; build.sh calls this with --models-only for the rest.
# Needs a finished build.sh run first (the T-51 and Mr. Handy sit in ~/Games/pax-build/extracted).
# Usage: build/sapper-quick.sh [--no-install | --models-only]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
SRC="$REPO/work/sapper/src"
from() {  # archive, file names: the tools' models, unpacked once
	local archive="$1" need=() f
	shift
	for f in "$@"; do [ -f "$SRC/$f" ] || need+=("$f"); done
	[ ${#need[@]} -eq 0 ] && return
	mkdir -p "$SRC"
	(cd "$SRC" && "$BAUNPACK" "$DATA/$archive" -- "${need[@]}" > /dev/null)
	for f in "${need[@]}"; do [ -f "$SRC/$f" ] || { echo "FAIL: $f is not in $archive" >&2; exit 1; }; done
}
from "DLCNukaWorld - Main.ba2" meshes/dlc04/clothes/operators/operators_lightarmor_leg{left,right}_go.nif
from "Fallout4 - Meshes.ba2" meshes/armor/combatarmor/m_torso_heavy.nif meshes/props/garage/{wrenchgarage02,screwdrivergarage01}.nif \
	meshes/weapons/railwayrifle/reflexsight.nif meshes/props/smithingtools/smithingtooltongs01.nif \
	meshes/setdressing/building/fireextinguisher/fireextinguisher01.nif meshes/props/militaryammobag.nif
from "DLCRobot - Main.ba2" meshes/actors/dlc01/robot/parts/{protectron/protectronsatchelwaistarmor_01,handy/handysatchelfrontarmor}.nif
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
mkdir "$NEW/arm"
# the parts do not need each other: made side by side
JOBS=()
run() {  # name, command: in the background, its words in a log
	local name="$1"
	shift
	"$@" > "$NEW/$name.log" 2>&1 &
	JOBS+=("$!:$name")
}
models() {  # the Handy's arm on the T-51 torso first, then the suit
	python3 -I "$REPO/models/writesapper.py" "$OUT/extracted" "$NEW/arm/SapperTorso.nif" && python3 -I "$REPO/models/writesappersuit.py" "$OUT/extracted" "$SRC" "$NEW"
}
run models models
if [ "${1:-}" != "--models-only" ]; then
	run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
	run script "$REPO/build/compile.sh" PAX:SapperHandy PAX:SapperSight
fi
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/Armor" "$MOD/Scripts/PAX"
cp "$NEW"/Sapper*.nif "$MOD/Meshes/PAX/Armor/"
[ "${1:-}" = "--models-only" ] && { echo "Sapper's models are in $MOD"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{SapperHandy,SapperSight}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

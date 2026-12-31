#!/usr/bin/env bash
# Quick Sapper rebuild: the paint, the six models, the three scripts and the plugin, then install. For when only Sapper changed; build.sh calls this with --models-only.
# Needs a finished build.sh run first (the T-45 sits in ~/Games/pax-build/extracted).
# Usage: build/sapper-quick.sh [--no-install | --models-only | --records]      --records: plugin and scripts only
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAX"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
SRC="${REPO%%/work/wt-*}/work/sapper/src"                     # where models/mockup_sapper45.py reads: a worktree has no work/ of its own
from() {  # archive, then file names: into his sources
	local archive="$DATA/$1"
	shift
	(cd "$SRC" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
if [ ! -f "$SRC/.sources45" ]; then                           # unpacked once
	mkdir -p "$SRC"
	from "Fallout4 - Meshes.ba2" meshes/furniture/sleepingbag01.nif meshes/armor/combatarmor/m_torso_heavy.nif meshes/props/quest/explosive01.nif \
		meshes/props/powercablespool.nif meshes/weapons/railwayrifle/reflexsight.nif
	from "Fallout4 - Materials.ba2" materials/setdressing/sleepingbag01.bgsm materials/actors/powerarmor/t45{arm,body,leg,helmet}01.bgsm
	for a in "$DATA/Fallout4 - Textures"*.ba2; do
		from "$(basename "$a")" textures/setdressing/sleepingbag01_d.dds textures/actors/powerarmor/t45{arm,body,leg,helmet}01_d.dds textures/actors/powerarmor/pa_palette_d.dds
	done
	for f in meshes/{furniture/sleepingbag01,armor/combatarmor/m_torso_heavy,props/quest/explosive01,props/powercablespool,weapons/railwayrifle/reflexsight}.nif \
		materials/setdressing/sleepingbag01.bgsm materials/actors/powerarmor/t45{arm,body,leg,helmet}01.bgsm \
		textures/setdressing/sleepingbag01_d.dds textures/actors/powerarmor/{t45arm01_d,t45body01_d,t45leg01_d,t45helmet01_d,pa_palette_d}.dds; do
		[ -f "$SRC/$f" ] || { echo "FAIL: $f is in none of the archives" >&2; exit 1; }
	done
	touch "$SRC/.sources45"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
mkdir -p "$NEW/mod/Meshes/PAX/Armor"
# the parts do not need each other: made side by side
JOBS=()
run() {  # name, command: in the background, its words in a log
	local name="$1"
	shift
	"$@" > "$NEW/$name.log" 2>&1 &
	JOBS+=("$!:$name")
}
if [ "${1:-}" != "--records" ]; then
	run models python3 -I "$REPO/models/writesapper45.py" "$OUT/extracted/meshes/actors/powerarmor/characterassets/mods" "$NEW/mod/Meshes/PAX/Armor"
	run paint python3 -I "$REPO/models/makesapper45.py" "$SRC" "$NEW/mod"
fi
if [ "${1:-}" != "--models-only" ]; then
	run plugin python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp"
	run script "$REPO/build/compile.sh" PAX:SapperDrop PAX:SapperBlanket PAX:SapperSight
fi
failed=0
for job in "${JOBS[@]}"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
# everything is made: only now touch the mod
mkdir -p "$MOD/Scripts/PAX"
cp -r "$NEW/mod/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "Sapper's models are in $MOD"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{SapperDrop,SapperBlanket,SapperSight}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

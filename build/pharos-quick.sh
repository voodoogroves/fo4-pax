#!/usr/bin/env bash
# Quick Pharos rebuild: his paint, models, scripts and the plugin, then install. For when only Pharos changed; build.sh calls this with --models-only for the rest.
# Needs a finished build.sh run first (the extracted T-51, its paint sources and the sentry launchers sit in ~/Games/pax-build/extracted).
# Usage: build/pharos-quick.sh [--no-install | --models-only]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
W="$REPO/work/pharos"
from() {  # folder under work/pharos, archive, file names: unpacked once, straight from the game
	local dir="$W/$1" archive="$2" need=()
	shift 2
	for f in "$@"; do [ -f "$dir/$f" ] || need+=("$f"); done
	[ ${#need[@]} -eq 0 ] && return
	mkdir -p "$dir"
	(cd "$dir" && "$BAUNPACK" "$archive" -- "${need[@]}" > /dev/null)
	for f in "${need[@]}"; do [ -f "$dir/$f" ] || { echo "FAIL: $f is not in $archive" >&2; exit 1; }; done
}
HOUSE=meshes/architecture/unique/lighthouse/lighthouse01.nif
POLE=meshes/dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif
KIT=meshes/setdressing/machinekit/machineparts/macconpaneldial02.nif
SUITNIF=meshes/dlc03/armor/divingsuit
from housing "$DATA/Fallout4 - Meshes.ba2" $HOUSE
from src "$DATA/DLCCoast - Main.ba2" $POLE
from src "$DATA/Fallout4 - Meshes.ba2" $KIT meshes/setdressing/valves/valve01.nif
from diver "$DATA/DLCCoast - Main.ba2" $SUITNIF/mhelmet.nif $SUITNIF/moutfit.nif
from tesla "$DATA/DLCRobot - Main.ba2" meshes/actors/dlc01/powerarmor/characterassets/mods/pa_t60_tesla_{l,r}arm.nif
from legs "$DATA/Fallout4 - Meshes.ba2" meshes/setdressing/boats/anchorstatic.nif
from legs "$DATA/DLCCoast - Main.ba2" meshes/dlc03/setdressing/boatingbuoy/buoyhangsm01.nif
from sights "$DATA/Fallout4 - Meshes.ba2" meshes/weapons/reconscope/recon_pistol_scope.nif meshes/weapons/handmade/scopes/pipereflexgow.nif
from real "$DATA/Fallout4 - Meshes.ba2" meshes/setdressing/habitat/raidercampropeknotlg.nif
from flash "$DATA/Fallout4 - Meshes.ba2" meshes/effects/explosiongrenadeemp.nif
# the Manwell rifle is Creation Club content, which Mod Organizer keeps in its overwrite folder (docs/compatibility.md)
MANWELL="$DATA/ccsbjfo4002_manwellrifle - main.ba2"
[ -f "$MANWELL" ] || MANWELL="$MO2/overwrite/ccsbjfo4002_manwellrifle - main.ba2"
from sights "$MANWELL" meshes/creationclub/ccsbjfo4002/manwellrifle/scope_1.nif
from paint "$DATA/Fallout4 - Materials.ba2" materials/actors/powerarmor/t51{arm,armg,body,helmet,leg}01.bgsm materials/actors/robot/sentry/sentryshoulderlauncher.bgsm \
	materials/architecture/unique/lighthouse/lighthousedetails01.bgsm
for f in actors/powerarmor/pa_palette_d actors/powerarmor/pat51_palette_d actors/sentrybot/shoulderlauncher_d architecture/unique/lighthouse/lighthousedetails01_d; do
	[ -f "$W/paint/textures/$f.dds" ] && continue
	for a in "$DATA/Fallout4 - Textures"*.ba2; do (mkdir -p "$W/paint" && cd "$W/paint" && "$BAUNPACK" "$a" -- "textures/$f.dds" > /dev/null 2>&1) || true; done
	[ -f "$W/paint/textures/$f.dds" ] || { echo "FAIL: textures/$f.dds is in no texture archive" >&2; exit 1; }
done

NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
CHAR="$MESHES/meshes/actors/powerarmor/characterassets"
LOG="$NEW/log"
run() {  # name, command: in the background, with its own log
	local name="$1"
	shift
	"$@" > "$LOG.$name" 2>&1 &
	JOBS["$name"]=$!
}
finish() {  # wait for them all; show the log of any that failed
	local bad=0
	for name in "${!JOBS[@]}"; do wait "${JOBS[$name]}" || { echo "FAIL: $name" >&2; tail -5 "$LOG.$name" >&2; bad=1; }; done
	JOBS=()
	[ $bad -eq 0 ] || exit 1
}
declare -A JOBS=()
SUIT="$REPO/models/writepharossuit.py"
# The beacon stands upright (owner, 2026-12-25: leaning, it hung in front of the launchers), its pole ending between them, with the launch tubes cut to 45%
# (owner, same day: "go with the short one"). FOOT and the lantern's floor move together.
FOOT=89
torso() {
	python3 -I "$REPO/models/writepharos.py" "$MESHES" "$W/src/$POLE" "$NEW/torso0.nif" 0 --foot $FOOT --y -27 --cut 119 --tubes 0.45 \
		--housing "$W/housing/$HOUSE" --housing-scale 0.038 --housing-base $((FOOT + 86)) --flame 1.0 --halo 10 --glow 4
	python3 -I "$SUIT" "$NEW/torso0.nif" "$NEW/PharosTorso.nif" body
}
run torso torso
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg helmet:Helmet; do
	run "${pair##*:}" python3 -I "$SUIT" "$CHAR/mods/pa_t51_${pair%%:*}.nif" "$NEW/Pharos${pair##*:}.nif" "${pair%%:*}"
done
finish
for pair in larm:LeftArm rarm:RightArm; do      # first person: the plain T-51's arms, in his paint
	run "${pair##*:}1st" python3 -I "$SUIT" "$CHAR/mods/pa_t51_${pair%%:*}_1st.nif" "$NEW/Pharos${pair##*:}_1st.nif" plain
done
# the light, in the middle of the lantern's flame (LANTERN in writepharossuit.py, which hangs the helmet's lamp point there, on the chest); 3520 is BEACON_INDEX in build/pharos.py
run lamp python3 -I "$REPO/models/writebeacon.py" "$CHAR/mods/pa_t51_headlamp.nif" "$NEW/PharosLamp.nif" 3520 --own 0,-27,184 "$NEW/PharosHelmet.nif" "$CHAR/skeleton.nif"
run paint python3 -I "$REPO/models/makepharos.py" "$W/paint" "$NEW/paint"
run flash python3 -I "$REPO/models/writeflash.py" "$W/flash/meshes/effects/explosiongrenadeemp.nif" "$NEW/PharosFlash.nif"
finish
if [ "${1:-}" != "--models-only" ]; then
	python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp" > /dev/null
	"$REPO/build/compile.sh" PAX:PharosFlash PAX:PharosFlashHit PAX:PharosBeacon
fi
# everything is made: only now touch the mod
mkdir -p "$MOD/Meshes/PAX/"{Effects,Armor} "$MOD/Scripts/PAX" "$MOD/Materials/PAX" "$MOD/Textures/PAX"
rm -f {"$MOD","$MO2/mods/PAX"}/Meshes/PAX/Armor/PharosTorsoShort.nif      # the torso test's second length
cp "$NEW/PharosFlash.nif" "$MOD/Meshes/PAX/Effects/"
cp "$NEW"/Pharos{Torso,LeftArm,RightArm,LeftLeg,RightLeg,Helmet,Lamp,LeftArm_1st,RightArm_1st}.nif "$MOD/Meshes/PAX/Armor/"
cp -r "$NEW/paint/." "$MOD/"
[ "${1:-}" = "--models-only" ] && { echo "Pharos's models and paint are in $MOD"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{PharosFlash,PharosFlashHit,PharosBeacon}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

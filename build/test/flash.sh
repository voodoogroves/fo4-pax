#!/usr/bin/env bash
# Put Pharos's flash, sensors and beacon test into PAX and install it: the current plugin plus three stand-in pieces, the flash's scripts and three models. Needs a finished build.sh run first.
# Take it out again: build/test/flash.sh --remove. A plain build/text-quick.sh also drops the pieces.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
if [ "${1:-}" = "--remove" ]; then
	rm -f {"$MOD","$MO2/mods/PAX"}/Meshes/PAX/{Effects/PharosFlash,Armor/PharosTorso,Armor/PharosLamp}.nif
	rm -f {"$MOD","$MO2/mods/PAX"}/Scripts/PAX/{PharosFlash,PharosFlashHit}.pex
	exec "$REPO/build/text-quick.sh"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
PA="actors/powerarmor/characterassets"
POLE="dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif"
HOUSE="architecture/unique/lighthouse/lighthouse01.nif"
mkdir "$NEW/src"
(cd "$NEW/src" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- $PA/mods/pa_t51_{body,headlamp,helmet}.nif $PA/skeleton.nif \
	actors/robot/parts/sentry{left,right}shoulderclustergrenadelauncher.nif $HOUSE effects/explosiongrenadeemp.nif > /dev/null
	"$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- $POLE > /dev/null)
IN="$NEW/src/meshes"
python3 -I "$REPO/models/writeflash.py" "$IN/effects/explosiongrenadeemp.nif" "$NEW/PharosFlash.nif"
# placed as in models/mockup_pharosfull.py: the beacon leans as the launchers do, and its pole ends between them
python3 -I "$REPO/models/writepharos.py" "$NEW/src" "$IN/$POLE" "$NEW/PharosTorso.nif" 0 --foot 97 --y -30.3 --lean 9.2 --cut 119 \
	--housing "$IN/$HOUSE" --housing-scale 0.038 --housing-base 183 --flame 1.0 --halo 8 --glow 3
# the light, from the middle of the lantern (suit space); 3520 is BEACON_INDEX in build/pharos.py
python3 -I "$REPO/models/writebeacon.py" "$IN/$PA/mods/pa_t51_headlamp.nif" "$NEW/PharosLamp.nif" 3520 --own 0,-15,192 "$IN/$PA/mods/pa_t51_helmet.nif" "$IN/$PA/skeleton.nif"
python3 -I "$REPO/build/test/build_flash.py" "$NEW/PAX.esp"
"$REPO/build/compile.sh" PAX:PharosFlash PAX:PharosFlashHit
[ "${1:-}" = "--build-only" ] && { echo "built and compiled, not installed"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{PharosFlash,PharosFlashHit}.pex "$MOD/Scripts/PAX/"
mkdir -p "$MOD/Meshes/PAX/"{Effects,Armor}
cp "$NEW/PharosFlash.nif" "$MOD/Meshes/PAX/Effects/"
cp "$NEW/PharosTorso.nif" "$NEW/PharosLamp.nif" "$MOD/Meshes/PAX/Armor/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
"$REPO/build/install-mo2.sh"

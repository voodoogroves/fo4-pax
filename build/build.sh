#!/usr/bin/env bash
# Build PAX from the installed game: models, plugin and script, laid out as an MO2 mod.
# Everything built is game-derived and goes outside git (default ~/Games/pax-build).
# Needs: Fallout 4 with Nuka-World and the handmade shotgun Creation Club content, the Creation
# Kit's compiler (build/compile.sh), and baunpack (Rhodes scripts/fo76utils/build-baunpack.sh).
# Usage: build/build.sh          Environment overrides: FO4, BAUNPACK, PAX_BUILD
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAX"

rm -rf "$MESHES" "$MOD"
mkdir -p "$MESHES" "$MOD/Meshes/PAX/Armor" "$MOD/Scripts/PAX"

extract() {  # archive, then name patterns
	local archive="$FO4/Data/$1"
	shift
	(cd "$MESHES" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
extract "Fallout4 - Meshes.ba2" actors/powerarmor/characterassets/ actors/character/characterassets/ \
	setdressing/ weapons/ props/ armor/raiderheavy02/ vehicles/automotive/automotivehub
extract "DLCNukaWorld - Main.ba2" actors/dlc04/overbosspowerarmor/overboss_lleg.nif
extract "ccFRSFO4001-HandmadeShotgun - Main.ba2" weapons/handmadeshotgun/

# One model at a time, with a memory cap: together they can fill a Steam Deck. The cap stays in
# the subshell, since reading the game's master file needs more address space.
(
ulimit -v 2500000
for pair in torso:ScrappyTorso helmet:ScrappyHelmet left:ScrappyLeftLeg right:ScrappyRightLeg \
	bladed:ScrappyBladedArm bladed1st:ScrappyBladedArm_1st brick:ScrappyBrickArm brick1st:ScrappyBrickArm_1st; do
	name="${pair#*:}"
	echo "model $name"
	timeout 300 python3 -I "$REPO/models/writeleg.py" "$MESHES" "$MOD/Meshes/PAX/Armor/$name.nif" \
		--piece "${pair%:*}" > "$OUT/$name.log" || { echo "FAIL $name, see $OUT/$name.log"; exit 1; }
done
)

python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
"$REPO/build/compile.sh" PAX:TorsoVolley
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/TorsoVolley.pex" "$MOD/Scripts/PAX/"
echo "built $MOD"

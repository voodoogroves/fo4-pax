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
extract "Fallout4 - Meshes.ba2" actors/supermutant/characterassets/
extract "Fallout4 - Materials.ba2" materials/actors/powerarmor/t45arm01.bgsm materials/actors/powerarmor/t45leg01.bgsm materials/actors/powerarmor/t45body01.bgsm materials/actors/powerarmor/t45helmet01.bgsm
for n in 1 2 3 4 5 6 7 8 9; do
	extract "Fallout4 - Textures$n.ba2" textures/actors/powerarmor/pa_palette_d
done
extract "DLCCoast - Main.ba2" dlc03/armor/erikson/erikson.nif
extract "DLCNukaWorld - Main.ba2" actors/dlc04/overbosspowerarmor/overboss_lleg.nif
extract "ccFRSFO4001-HandmadeShotgun - Main.ba2" weapons/handmadeshotgun/
# Pack Pouncer: the Pack's fur, feather and mask meshes (the models also use weapons/knuckles and the X-01 jetpack above).
extract "DLCNukaWorld - Main.ba2" meshes/dlc04/armor/pack/pack_underarmor_04_m.nif \
	meshes/dlc04/armor/pack/dlc04_zoogang_ultralightchest_02_m.nif meshes/dlc04/armor/pack/dlc04_zoogang_mask02_m.nif
# Cherry Bomb: the sentry's shoulder launchers, the sports car (its tail fin, lights and chrome), the Nuka-Girl glass helmet,
# and the T-51 materials, textures and palettes (paint, chrome and straps).
extract "Fallout4 - Meshes.ba2" meshes/actors/robot/characterassets/mrhandy.nif
extract "Fallout4 - Meshes.ba2" meshes/actors/robot/parts/sentryleftshoulderclustergrenadelauncher.nif \
	meshes/actors/robot/parts/sentryrightshoulderclustergrenadelauncher.nif meshes/vehicles/automotive/sportscar01.nif
extract "DLCNukaWorld - Main.ba2" meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_helmetglass.nif \
	meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_body.nif
extract "Fallout4 - Materials.ba2" materials/actors/powerarmor/t51arm01.bgsm materials/actors/powerarmor/t51armg01.bgsm \
	materials/actors/powerarmor/t51body01.bgsm materials/actors/powerarmor/t51helmet01.bgsm materials/actors/powerarmor/t51leg01.bgsm \
	materials/vehicles/automotive/sportscar02.bgsm
for tex in "$FO4"/Data/Fallout4\ -\ Textures*.ba2; do
	extract "$(basename "$tex")" textures/actors/powerarmor/pat51_palette_d.dds \
		textures/actors/powerarmor/t51body01_d.dds textures/actors/powerarmor/t51body01_s.dds textures/actors/powerarmor/t51leg01_d.dds \
		textures/actors/powerarmor/t51leg01_s.dds textures/actors/powerarmor/t51arm01_d.dds textures/actors/powerarmor/t51helmet01_d.dds \
		textures/actors/sentrybot/shoulderlauncher_d.dds textures/actors/sentrybot/shoulderlauncher_s.dds || true
done
extract "DLCNukaWorld - Textures.ba2" textures/dlc04/clothes/nukaspacegirl/nukaspacegirl_helmet_d.dds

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

# The Super T45: the green look, the left arm (the T-45 arm with the super mutant gauntlet shield)
# the right arm (bladed helmet on the shoulder, cloth wrap) the legs (cage knee guard, chain band, cloth) and the torso (heavy armor plate, waistcloth).
python3 -I "$REPO/models/makegreen.py" "$MESHES" "$MOD"
mkdir -p "$OUT/super"
rm -f "$OUT/super/shield.nif"
python3 -I "$REPO/models/placeshield.py" "$MESHES/meshes" "$OUT/super" --slide 0 --tilt -12 --roll -40 --out 5.0 \
	--arm pa_t45_larm.nif --mounts --no-render --write "$OUT/super/shield.nif" > "$OUT/SuperLeftArm.log"
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45LeftArm.nif" "$OUT/super/shield.nif"
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45LeftArm_1st.nif" --first
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45RightArm.nif" --piece right
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45RightArm_1st.nif" --piece right --first
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45LeftLeg.nif" --piece lleg
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45RightLeg.nif" --piece rleg
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45Torso.nif" --piece torso
python3 -I "$REPO/models/writesuper.py" "$MESHES" "$MOD/Meshes/PAX/Armor/SuperT45Helmet.nif" --piece helm

# The Cherry Bomb T-51: the paint, straps and chrome (materials and textures), then the six models. First person is the plain T-51's.
python3 -I "$REPO/models/makecherry.py" "$MESHES" "$MOD"
python3 -I "$REPO/models/makestraps.py" "$MESHES" "$MOD"
python3 -I "$REPO/models/makechrome.py" "$MESHES" "$MOD"
CB="$MOD/Meshes/PAX/Armor"
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombTorso.nif"
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombLeftArm.nif" --piece larm
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombRightArm.nif" --piece rarm
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombLeftLeg.nif" --piece lleg
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombRightLeg.nif" --piece rleg
python3 -I "$REPO/models/writebowl.py" "$MESHES" "$MESHES/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_helmetglass.nif" "$CB/CherryBombHelmet.nif" \
	--cowl "$MESHES/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_body.nif" --chrome
PA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg; do
	cp "$PA/pa_t51_${pair%%:*}_1st.nif" "$CB/CherryBomb${pair##*:}_1st.nif" 2>/dev/null || true
done
cp "$PA/pa_t51_body_1st.nif" "$CB/CherryBombTorso_1st.nif" 2>/dev/null || true

# The Sapper T-51 torso: the Handy's pincer arm on the back plate. First person is the plain T-51's.
python3 -I "$REPO/models/writesapper.py" "$MESHES" "$CB/SapperTorso.nif"

# Pack Pouncer on the X-01: fur, feathers, blades, mask, collar and jetpack nozzles. First person is the plain X-01's.
BB="$MOD/Meshes/PAX/Armor"
for pair in rarm:RightArm larm:LeftArm lleg:LeftLeg rleg:RightLeg body:Torso helmet:Helmet; do
	python3 -I "$REPO/models/writebearowl.py" "$MESHES" "$BB/BearOwl${pair##*:}.nif" --piece "${pair%%:*}"
done
XA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
for pair in rarm:RightArm larm:LeftArm; do
	cp "$XA/pa_x1_${pair%%:*}_1st.nif" "$BB/BearOwl${pair##*:}_1st.nif"
done
cp "$XA/pa_x1_body_1st.nif" "$BB/BearOwlTorso_1st.nif" 2>/dev/null || true

python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
"$REPO/build/compile.sh" PAX:TorsoVolley PAX:SuperPiece PAX:SuperDisguise
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{TorsoVolley,SuperPiece,SuperDisguise}.pex "$MOD/Scripts/PAX/"
echo "built $MOD"

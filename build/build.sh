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
extract "Fallout4 - Materials.ba2" materials/actors/powerarmor/t60arm01.bgsm materials/actors/powerarmor/t60leg01.bgsm materials/actors/powerarmor/t60body01.bgsm materials/actors/powerarmor/t60helmet01.bgsm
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
# Sentry: the sentry bot's armor shells (mockups only so far, models/mockup_sentry.py).
extract "Fallout4 - Meshes.ba2" meshes/actors/robot/parts/
extract "Fallout4 - Meshes.ba2" meshes/actors/robot/characterassets/skeletonsentrybodypart.nif
extract "DLCRobot - Main.ba2" meshes/actors/dlc01/robot/parts/sentrybot/sentryhead
extract "DLCRobot - Main.ba2" meshes/dlc01/armor/roboarmor/
extract "Fallout4 - Meshes.ba2" meshes/setdressing/sidewalkclutter/roadmanholefree01.nif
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
# the subshell, since reading the game's master file needs more address space. These are Scrappy's bases; the finished ones come next.
rm -rf "$OUT/scrappy-base"
mkdir -p "$OUT/scrappy-base"
(
ulimit -v 2500000
for pair in torso:ScrappyTorso helmet:ScrappyHelmet left:ScrappyLeftLeg right:ScrappyRightLeg \
	bladed:ScrappyBladedArm bladed1st:ScrappyBladedArm_1st brick:ScrappyBrickArm brick1st:ScrappyBrickArm_1st; do
	name="${pair#*:}"
	echo "model $name"
	timeout 300 python3 -I "$REPO/models/writeleg.py" "$MESHES" "$OUT/scrappy-base/$name.nif" \
		--piece "${pair%:*}" > "$OUT/$name.log" || { echo "FAIL $name, see $OUT/$name.log"; exit 1; }
done
)
"$REPO/build/scrappy-quick.sh" --models-only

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
# The mockups these two suits are built from read their parts from the git-ignored work folder, so a fresh copy of the repo needs them unpacked.
work_from() {  # folder under work, file names in the game's meshes: unpacked once
	local dir="$REPO/work/$1" f need=()
	shift
	for f in "$@"; do [ -f "$dir/$f" ] || need+=("$f"); done
	[ ${#need[@]} -eq 0 ] && return
	mkdir -p "$dir"
	(cd "$dir" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- "${need[@]}" > /dev/null)
	for f in "${need[@]}"; do [ -f "$dir/$f" ] || { echo "FAIL: $f is not in the game's meshes" >&2; exit 1; }; done
}
work_from cars meshes/vehicles/automotive/sportscar01.nif meshes/actors/robot/parts/torsosentrybot.nif meshes/actors/robot/parts/sentry{left,right}shoulderclustergrenadelauncher.nif
work_from sapper meshes/actors/robot/characterassets/mrhandy.nif meshes/actors/robot/parts/sawhand.nif
CB="$MOD/Meshes/PAX/Armor"
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombTorso.nif"
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombLeftArm.nif" --piece larm
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombRightArm.nif" --piece rarm
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombLeftLeg.nif" --piece lleg
python3 -I "$REPO/models/writecherrybomb.py" "$MESHES" "$CB/CherryBombRightLeg.nif" --piece rleg
python3 -I "$REPO/models/writebowl.py" "$MESHES" "$MESHES/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_helmetglass.nif" "$CB/CherryBombHelmet.nif" \
	--cowl "$MESHES/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_body.nif" --chrome
# The launchers' shell and small bombs, glowing white.
extract "Fallout4 - Meshes.ba2" meshes/effects/cluster01projectile.nif meshes/effects/clusterminiprojectile.nif
python3 -I "$REPO/models/writeflare.py" "$MESHES" "$MOD/Meshes/PAX/Effects"
PA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg; do
	cp "$PA/pa_t51_${pair%%:*}_1st.nif" "$CB/CherryBomb${pair##*:}_1st.nif" 2>/dev/null || true
done
cp "$PA/pa_t51_body_1st.nif" "$CB/CherryBombTorso_1st.nif" 2>/dev/null || true

# Sapper on the T-45: olive paint, khaki pads strapped on, a blast collar, the bomb sight.
"$REPO/build/sapper-quick.sh" --models-only

# Sentry on the T-60: sentry-bot arms, legs and chest plate, a manhole-cover shield. The helmet stays the T-60's. First person is the plain T-60's.
SN="$MOD/Meshes/PAX/Armor"
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg helm:Helmet body:Torso; do
	python3 -I "$REPO/models/writesentry.py" "$MESHES" "$SN/Sentry${pair##*:}.nif" --piece "${pair%%:*}"
done
TA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
# The torso (made above by writesentry.py --piece body) is the T-60 body with only its front chest plate on the sentry texture.
for pair in larm:LeftArm rarm:RightArm body:Torso; do
	cp "$TA/pa_t60_${pair%%:*}_1st.nif" "$SN/Sentry${pair##*:}_1st.nif" 2>/dev/null || true
done
"$REPO/build/sentry-paint.sh"

# Berserker on the T-60: Wasteland sentry plates and spikes (models/writeberserker.py reads the plates from the git-ignored work/berserker/src).
mkdir -p "$REPO/work/berserker/src"
(cd "$REPO/work/berserker/src" && "$BAUNPACK" "$FO4/Data/DLCRobot - Main.ba2" -- meshes/actors/dlc01/robot/parts/sentrybot/ > /dev/null)
python3 -I "$REPO/models/writeberserker.py" "$MESHES" "$SN"
for pair in larm:LeftArm rarm:RightArm body:Torso; do
	cp "$TA/pa_t60_${pair%%:*}_1st.nif" "$SN/Berserker${pair##*:}_1st.nif" 2>/dev/null || true
done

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

# The Dark Whisperer on the X-01: bone, horror and glowing growth. Its plant, vine and sprout sources are the base game's (and Far Harbor's and
# Nuka-World's) landscape plants, extracted once into the git-ignored work/whisperer/ (the writers read them from there).
W="$REPO/work/whisperer"
extract_work() {  # folder under work/whisperer, archive, then name patterns
	local dir="$W/$1" archive="$FO4/Data/$2"
	shift 2
	mkdir -p "$dir"
	(cd "$dir" && "$BAUNPACK" "$archive" -- "$@" > /dev/null)
}
if [ ! -f "$W/.sources" ]; then
	for dir in vines plants sprouts; do
		extract_work "$dir" "Fallout4 - Meshes.ba2" meshes/landscape/plants/
		extract_work "$dir" "DLCNukaWorld - Main.ba2" meshes/dlc04/landscape/plants/
	done
	extract_work plants "DLCCoast - Main.ba2" meshes/dlc03/landscape/plants/blight01.nif
	extract_work plants "Fallout4 - Materials.ba2" materials/landscape/plants/
	extract_work plants "DLCNukaWorld - Main.ba2" materials/dlc04/landscape/plants/
	extract_work hood "Fallout4 - Meshes.ba2" meshes/armor/raider03/hoodgo.nif
	extract_work . "DLCNukaWorld - Main.ba2" meshes/actors/dlc04/brahmiluff/lbrahmiluffhorns01.nif
	extract_work . "Fallout4 - Meshes.ba2" meshes/actors/brahmin/characterassets/brahminhorns01l.nif
	touch "$W/.sources"
fi
X01="$OUT/x01mat"
AURA="$OUT/aura"
mkdir -p "$X01" "$AURA"
(cd "$X01" && "$BAUNPACK" "$FO4/Data/Fallout4 - Materials.ba2" -- materials/actors/powerarmor/x1 > /dev/null)
(cd "$AURA" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- meshes/effects/shaderparticles/legendaryradiationfxsp.nif > /dev/null)
WH="$MOD/Meshes/PAX/Whisperer"
mkdir -p "$WH"
"$REPO/build/whisperer-quick.sh" --models-only
python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_larm_1st.nif" "$WH/LeftArm_1st.nif"
python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_rarm_1st.nif" "$WH/RightArm_1st.nif"
[ -f "$XA/pa_x1_body_1st.nif" ] && python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_body_1st.nif" "$WH/Torso_1st.nif"
for v in G H K; do python3 -I "$REPO/models/writeaura.py" "$AURA" "$WH/AuraParticles$v.nif" $v; done
python3 -I "$REPO/models/writeglow.py" "$W/plants" "$MOD" 3

# Pharos on the T-51: the diver helmet, beacon, launchers, scopes, gauges, rope and anchor, in bronze and verdigris.
"$REPO/build/pharos-quick.sh" --models-only
# Juggernaut on the T-51: sentry bot armor and tank parts, in ivory, dark gray and old gold.
"$REPO/build/juggernaut-quick.sh" --models-only
# Kaiju on the T-45: robot plates, trapper scrap, horns and pipe guns, in rust and army green.
"$REPO/build/kaiju-quick.sh" --models-only

# The ten tapes in hazard orange and bone.
"$REPO/build/tape-paint.sh"
# Pax's Place: the cleaner stove, chemistry station, cabinets and display.
"$REPO/build/paxsplace-clean.sh"

python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
"$REPO/build/compile.sh" PAX:Defend PAX:CherryLauncher PAX:CherryFlareHit PAX:TorsoVolley PAX:SuperPiece PAX:SuperHelmet PAX:SuperDisguise PAX:GoatBreath PAX:GoatAura PAX:GoatMadness PAX:SentryTaunt PAX:SentryGuardian PAX:BerserkerRoar PAX:BerserkerLust PAX:PouncerSputter PAX:PouncerFear PAX:PharosFlash PAX:PharosBeacon PAX:RamPlate PAX:Countermeasures PAX:ReturnFire PAX:ReturnFireHit PAX:SmokePuff PAX:KaijuGuns PAX:SapperDrop PAX:SapperBlanket PAX:SapperSight PAX:Training PAX:Furnished PAX:AtEase PAX:FineManipulation PAX:ForceEntry Fragments:Perks:PAXForceEntry Fragments:Terminals:PAXTraining Fragments:Terminals:PAXDividends PAX:Tapes PAX:Hunt PAX:SuitTape Fragments:Terminals:PAXTapes
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{Furnished,AtEase,FineManipulation,ForceEntry,Defend,CherryLauncher,CherryFlareHit,TorsoVolley,SuperPiece,SuperHelmet,SuperDisguise,GoatBreath,GoatAura,GoatMadness,SentryTaunt,SentryGuardian,BerserkerRoar,BerserkerLust,PouncerSputter,PouncerFear,PharosFlash,PharosBeacon,RamPlate,Countermeasures,ReturnFire,ReturnFireHit,SmokePuff,KaijuGuns,SapperDrop,SapperBlanket,SapperSight,Training,Tapes,Hunt,SuitTape}.pex "$MOD/Scripts/PAX/"
mkdir -p "$MOD/Scripts/Fragments/Terminals" "$MOD/Scripts/Fragments/Perks"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/Fragments/Perks/PAXForceEntry.pex" "$MOD/Scripts/Fragments/Perks/"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/Fragments/Terminals/"{PAXTraining,PAXDividends,PAXTapes}.pex "$MOD/Scripts/Fragments/Terminals/"
echo "built $MOD"

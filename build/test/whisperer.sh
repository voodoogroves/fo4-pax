#!/usr/bin/env bash
# Build the Dark Whisperer look test (vines and moss on four X-01 pieces) and copy it into the MO2 mod "PAX Whisperer Test".
# Close the game first. Needs the vine meshes in work/whisperer/vines/meshes (see docs/whisperer/notes.md).
# Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAXWhispererTest"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Whisperer Test"
rm -rf "$MOD"
mkdir -p "$MOD/Meshes/PAX/Whisperer"
W="$MOD/Meshes/PAX/Whisperer"
# The head vines are parked (2026-12-15): the helmet is the X-01 one with only the horn ridge from models/plants.py.
# The fixed dark paint: PAINT=green (default) or purple; a palette and four materials (models/makedark.py), named in every model below.
X01="$OUT/x01mat"
[ -f "$X01/materials/actors/powerarmor/x1arm01.bgsm" ] || (mkdir -p "$X01" && cd "$X01" && baunpack "$HOME/.local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4 - Materials.ba2" -- actors/powerarmor/x1 > /dev/null)
python3 -I "$REPO/models/makedark.py" "$X01" "$MESHES/textures/actors/powerarmor/pa_palette_d.dds" "$MOD" "${PAINT:-green}"
for pair in body:Torso larm:LeftArm rarm:RightArm helmet:Helmet lleg:LeftLeg rleg:RightLeg; do
	python3 -I "$REPO/models/writewhisperer.py" "$MESHES" "$W/${pair##*:}.nif" --piece "${pair%%:*}"
done
XA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_larm_1st.nif" "$W/LeftArm_1st.nif"
python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_rarm_1st.nif" "$W/RightArm_1st.nif"
[ -f "$XA/pa_x1_body_1st.nif" ] && python3 -I "$REPO/models/makedark.py" --nif "$XA/pa_x1_body_1st.nif" "$W/Torso_1st.nif"
AURA="$OUT/aura"
[ -f "$AURA/meshes/effects/shaderparticles/legendaryradiationfxsp.nif" ] || (mkdir -p "$AURA" && cd "$AURA" && baunpack "$HOME/.local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4 - Meshes.ba2" -- legendaryradiationfxsp.nif > /dev/null)
for v in G H K; do python3 -I "$REPO/models/writeaura.py" "$AURA" "$W/AuraParticles$v.nif" $v; done
# The aura is the vanilla green radiation shader (no files of ours). The smoke and fire tests (models/writeaura.py, variants A to F in
# build_whisperer.py, see docs/whisperer/notes.md) are not built: set AURA_LAB=1 and LIVE there to bring them back.
if [ -n "${AURA_LAB:-}" ]; then
	mkdir -p "$MOD/Textures/PAX/Whisperer"
	python3 -I "$REPO/models/writeaura.py" --gradient "$MOD/Textures/PAX/Whisperer/AuraGrad.dds"
	for v in A B C D F; do python3 -I "$REPO/models/writeaura.py" "$AURA" "$W/AuraParticles$v.nif" $v; done
fi
# The plants' glow: brighter copies of their materials (GLOW is the emittance multiple, default 3; 1 is vanilla). Needs the extracted
# materials in work/whisperer/plants/materials (see docs/whisperer/notes.md).
python3 -I "$REPO/models/writeglow.py" "$REPO/work/whisperer/plants" "$MOD" "${GLOW:-3}"
# The arms' scripts: the left arm's block pulse and the right arm's reach (compile first: build/compile.sh PAX:WhispererPulse PAX:WhispererReach PAX:WhispererRoar).
mkdir -p "$MOD/Scripts/PAX"
for name in WhispererPulse WhispererReach WhispererRoar; do
	PEX="$HOME/Games/papyrus/out/PAX/$name.pex"
	[ -f "$PEX" ] || { echo "compile PAX:$name first" >&2; exit 1; }
	cp "$PEX" "$MOD/Scripts/PAX/"
done
python3 -I "$REPO/build/test/build_whisperer.py" "$MOD/PAXWhispererTest.esp"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
rm -rf "$DEST/Meshes/PAX/Whisperer" "$DEST/Textures/PAX/Whisperer" "$DEST/Materials/PAX/Whisperer" "$DEST/Scripts/PAX/WhispererPulse.pex" "$DEST/Scripts/PAX/WhispererReach.pex"      # our own files only: a piece dropped from the build must not linger in the installed mod
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"

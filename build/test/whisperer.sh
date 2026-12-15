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
# The head is parked (2026-12-15): the helmet is the plain X-01 one. HEAD=1 builds the head vines (models/writewhisperer.py --piece helmet).
for pair in body:Torso larm:LeftArm rarm:RightArm helmet:Helmet lleg:LeftLeg rleg:RightLeg; do
	if [ "${pair%%:*}" = helmet ] && [ -z "${HEAD:-}" ]; then
		cp "$MESHES/meshes/actors/powerarmor/characterassets/mods/pa_x1_helmet.nif" "$W/Helmet.nif"
		continue
	fi
	python3 -I "$REPO/models/writewhisperer.py" "$MESHES" "$W/${pair##*:}.nif" --piece "${pair%%:*}"
done
XA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
cp "$XA/pa_x1_larm_1st.nif" "$W/LeftArm_1st.nif"
cp "$XA/pa_x1_rarm_1st.nif" "$W/RightArm_1st.nif"
cp "$XA/pa_x1_body_1st.nif" "$W/Torso_1st.nif" 2>/dev/null || true
python3 -I "$REPO/build/test/build_whisperer.py" "$MOD/PAXWhispererTest.esp"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
rm -rf "$DEST/Meshes/PAX/Whisperer"      # our own files only: a piece dropped from the build must not linger in the installed mod
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"

#!/bin/bash
# Quick Sentry rebuild: the five Sentry models and the plugin, then install. For when only the Sentry changed; build.sh does everything.
# Needs a finished build.sh run first (the extracted assets and the other suits' models sit in ~/Games/pax-build).
# Usage: build/sentry-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAX"
SN="$MOD/Meshes/PAX/Armor"
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg helm:Helmet body:Torso; do
	rm -f "$SN/Sentry${pair##*:}.nif"
	python3 -I "$REPO/models/writesentry.py" "$MESHES" "$SN/Sentry${pair##*:}.nif" --piece "${pair%%:*}" | tail -1
done
TA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
for pair in larm:LeftArm rarm:RightArm body:Torso; do
	cp -f "$TA/pa_t60_${pair%%:*}_1st.nif" "$SN/Sentry${pair##*:}_1st.nif" 2>/dev/null || true
done
(cd "$MESHES" && "${BAUNPACK:-$HOME/.local/bin/baunpack}" "${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data/Fallout4 - Materials.ba2" -- materials/actors/powerarmor/t60arm01.bgsm materials/actors/powerarmor/t60leg01.bgsm materials/actors/powerarmor/t60body01.bgsm materials/actors/powerarmor/t60helmet01.bgsm >/dev/null)
"$REPO/build/sentry-paint.sh"
"$REPO/build/compile.sh" PAX:SentryTaunt PAX:SentryGuardian
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{SentryTaunt,SentryGuardian}.pex "$MOD/Scripts/PAX/"
rm -f "$MOD/PAX.esp"
python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

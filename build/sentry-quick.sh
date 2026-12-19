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
"$REPO/build/compile.sh" PAX:SentryTaunt
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/SentryTaunt.pex" "$MOD/Scripts/PAX/"
rm -f "$MOD/PAX.esp"
python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

#!/usr/bin/env bash
# Quick Pack Pouncer rebuild: his scripts and the plugin, then install. The models are left as they are (build.sh makes them).
# Needs a finished build.sh run first. Usage: build/pouncer-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp" > /dev/null
"$REPO/build/compile.sh" PAX:PouncerSputter PAX:PouncerFear
mkdir -p "$MOD/Scripts/PAX"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{PouncerSputter,PouncerFear}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"

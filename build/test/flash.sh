#!/usr/bin/env bash
# Put Pharos's flash and sensors test into PAX and install it: the current plugin plus two stand-in pieces, and the flash's scripts. Needs a finished build.sh run first.
# Take it out again: build/test/flash.sh --remove. A plain build/text-quick.sh also drops the pieces.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
if [ "${1:-}" = "--remove" ]; then
	rm -f {"$MOD","$MO2/mods/PAX"}/Scripts/PAX/{PharosFlash,PharosFlashHit}.pex
	exec "$REPO/build/text-quick.sh"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/test/build_flash.py" "$NEW/PAX.esp"
"$REPO/build/compile.sh" PAX:PharosFlash PAX:PharosFlashHit
[ "${1:-}" = "--build-only" ] && { echo "built and compiled, not installed"; exit 0; }
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{PharosFlash,PharosFlashHit}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
"$REPO/build/install-mo2.sh"

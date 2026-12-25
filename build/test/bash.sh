#!/usr/bin/env bash
# Put the bash test into PAX and install it: the current plugin plus one test ability, and its script. Needs a finished build.sh run first.
# Take it out again: build/test/bash.sh --remove. A plain build/text-quick.sh also drops the ability.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
if [ "${1:-}" = "--remove" ]; then
	rm -f "$MOD/Scripts/PAX/BashTest.pex" "$MO2/mods/PAX/Scripts/PAX/BashTest.pex"
	exec "$REPO/build/text-quick.sh"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/test/build_bash.py" "$NEW/PAX.esp"
"$REPO/build/compile.sh" PAX:BashTest
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/BashTest.pex" "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
"$REPO/build/install-mo2.sh"

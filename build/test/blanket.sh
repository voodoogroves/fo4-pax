#!/usr/bin/env bash
# Put the friend's blast protection test into PAX and install it: the current plugin plus a perk, an effect and a spell, and its script.
# Also takes the finished catch test out. Needs a finished build.sh run first. --build-only checks that it builds and touches no mod.
# Take it out again: build/test/blanket.sh --remove. A plain build/text-quick.sh also drops the records.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if [ "${1:-}" != "--build-only" ] && "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
if [ "${1:-}" = "--remove" ]; then
	rm -f "$MOD/Scripts/PAX/"{BlanketTest,BlanketCover}.pex "$MO2/mods/PAX/Scripts/PAX/"{BlanketTest,BlanketCover}.pex
	exec "$REPO/build/text-quick.sh"
fi
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/test/build_blanket.py" "$NEW/PAX.esp"
"$REPO/build/compile.sh" PAX:BlanketTest PAX:BlanketCover
[ "${1:-}" != "--build-only" ] || exit 0
rm -f "$MO2/mods/PAX/Scripts/PAX/CatchTest.pex"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{BlanketTest,BlanketCover}.pex "$MOD/Scripts/PAX/"
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
"$REPO/build/install-mo2.sh"

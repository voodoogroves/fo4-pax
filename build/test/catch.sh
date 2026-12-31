#!/usr/bin/env bash
# Put the grenade-catch test (papyrus/PAX/CatchTest.psc) into the installed MO2 mod PAX: one loose script, the plugin is not touched.
# Take it out again: build/test/catch.sh --remove.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
SCRIPTS="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX/Scripts/PAX"
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
if [ "${1:-}" = "--remove" ]; then
	rm -f "$SCRIPTS/CatchTest.pex"
	echo "removed"
	exit 0
fi
[ -d "$SCRIPTS" ] || { echo "PAX is not installed in $SCRIPTS" >&2; exit 1; }
"$REPO/build/compile.sh" PAX:CatchTest
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/CatchTest.pex" "$SCRIPTS/"
cmp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/CatchTest.pex" "$SCRIPTS/CatchTest.pex"
echo "installed $SCRIPTS/CatchTest.pex"

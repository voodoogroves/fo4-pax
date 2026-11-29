#!/usr/bin/env bash
# Copy a finished build (build/build.sh) into the MO2 mod "PAX". Close the game first, then tick
# the mod in MO2. Environment overrides: PAX_BUILD, MO2
set -euo pipefail
SRC="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
[ -f "$SRC/PAX.esp" ] || { echo "nothing built in $SRC" >&2; exit 1; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$MO2/mods/PAX"
cp -r "$SRC/." "$MO2/mods/PAX/"
diff -r -x meta.ini "$SRC" "$MO2/mods/PAX"
echo "installed $MO2/mods/PAX"

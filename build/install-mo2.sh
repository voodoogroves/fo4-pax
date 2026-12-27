#!/usr/bin/env bash
# Copy a finished build (build/build.sh) into the MO2 mod "PAX", or another of ours into its own: build/install-mo2.sh PAL. Close the game first, then tick
# the mod in MO2. Environment overrides: PAX_BUILD, MO2
set -euo pipefail
NAME="${1:-PAX}"
SRC="${PAX_BUILD:-$HOME/Games/pax-build}/$NAME"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
[ -f "$SRC/$NAME.esp" ] || { echo "nothing built in $SRC" >&2; exit 1; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$MO2/mods/$NAME"
cp -r "$SRC/." "$MO2/mods/$NAME/"
diff -r -x meta.ini "$SRC" "$MO2/mods/$NAME"
echo "installed $MO2/mods/$NAME"

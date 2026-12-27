#!/usr/bin/env bash
# Build PAX-Weapons (models and plugin) and copy it into the MO2 mod "PAX-Weapons". Close the game first, then tick
# the mod in MO2. Takes a few seconds. Environment overrides: MO2, MESHES (vanilla meshes, listed in models/writeblades.py),
# PAX_WEAPONS_BUILD.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
MESHES="${MESHES:-$HOME/Repos/fo4-pax/work/weapons/study}"
OUT="${PAX_WEAPONS_BUILD:-$HOME/Games/pax-build}/PAX-Weapons"
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$OUT/Meshes/PAXWeapons" "$MO2/mods/PAX-Weapons"
python3 -I "$REPO/models/writeblades.py" "$MESHES" "$OUT/Meshes/PAXWeapons"
mv -f "$OUT/Meshes/PAXWeapons/assaultronarmblade.nif" "$OUT/Meshes/PAXWeapons/AssaultronArmBlade.nif"
# the Shishkebab is retired (2026-12-27): its model still builds, but is not installed
rm -f {"$OUT","$MO2/mods/PAX-Weapons"}/Meshes/PAXWeapons/{shishkebabarmblade,ShishkebabArmBlade}.nif
python3 -I "$REPO/build/weapons/build_weapons.py" "$OUT/PAX-Weapons.esp"
cp -r "$OUT/." "$MO2/mods/PAX-Weapons/"
diff -r -x meta.ini "$OUT" "$MO2/mods/PAX-Weapons"
echo "installed $MO2/mods/PAX-Weapons"

#!/usr/bin/env bash
# Build Kaiju's looks-only test suit and copy it into the MO2 mod "PAX Kaiju Test". Close the game first.
# Needs a finished build.sh run (the T-45 models) and the parts in work/kaiju/src (docs/kaiju/notes.md, "Test suit").
# Usage: build/test/kaiju.sh [--no-install] [knob=value ...]      knobs go to the mockup, e.g. tires=0
# Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${REPO%%/work/wt-*}/work/kaiju/src"                      # a worktree has no work/ of its own
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAXKaiju"
AURA="$OUT/aura"                                               # the vanilla particle files the haze is made from
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
DEST="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX Kaiju Test"
INSTALL=1
[ "${1:-}" = "--no-install" ] && { INSTALL=0; shift; }
for f in legendaryradiationfxsp legendarypoisonfxsp; do
	[ -f "$AURA/meshes/effects/shaderparticles/$f.nif" ] && continue
	mkdir -p "$AURA" && (cd "$AURA" && "${BAUNPACK:-$HOME/.local/bin/baunpack}" "$FO4/Data/Fallout4 - Meshes.ba2" -- "meshes/effects/shaderparticles/$f.nif" > /dev/null)
done
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
mkdir -p "$NEW/mod/Meshes/PAX/Armor"
python3 -I "$REPO/models/writekaiju.py" "$OUT/extracted/meshes/actors/powerarmor/characterassets/mods" "$NEW/mod/Meshes/PAX/Armor" "$@" > "$NEW/models.log" 2>&1 & A=$!
python3 -I "$REPO/models/makekaiju.py" "$SRC" "$NEW/mod" > "$NEW/paint.log" 2>&1 & B=$!
python3 -I "$REPO/build/test/build_kaiju.py" "$NEW/mod/PAXKaijuTest.esp" > "$NEW/plugin.log" 2>&1 & C=$!
{ python3 -I "$REPO/models/writeaura.py" "$AURA" "$NEW/mod/Meshes/PAX/KaijuAuraGlow.nif" Glow && python3 -I "$REPO/models/writeaura.py" "$AURA" "$NEW/mod/Meshes/PAX/KaijuAuraSmoke.nif" Smoke; } > "$NEW/haze.log" 2>&1 & E=$!
failed=0
for job in "$A:models" "$B:paint" "$C:plugin" "$E:haze"; do
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
rm -rf "$MOD"
mv "$NEW/mod" "$MOD"
echo "built $MOD"
[ $INSTALL = 1 ] || exit 0
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"

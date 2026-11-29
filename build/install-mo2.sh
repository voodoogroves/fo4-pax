#!/usr/bin/env bash
# Copy our compiled scripts into their own MO2 mod. Compile first (build/compile.sh).
# Tick the mod in MO2 yourself. Environment overrides: PAPYRUS_HOME, MO2
set -euo pipefail
OUT="${PAPYRUS_HOME:-$HOME/Games/papyrus}/out"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
MOD="$MO2/mods/PAX Script Spike"
REPO="$(cd "$(dirname "$0")/.." && pwd)"

# Only scripts that have a source in this repo are installed.
cd "$REPO/papyrus"
find . -name '*.psc' | while read -r src; do
	rel="${src#./}"; rel="${rel%.psc}.pex"
	install -D -m 644 "$OUT/$rel" "$MOD/Scripts/$rel"
	echo "installed Scripts/$rel"
done

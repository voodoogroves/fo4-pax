#!/usr/bin/env bash
# Quick Dark Whisperer rebuild: his six models (models/writewhisperer2.py), their textures and the armor's paint, then install. Records and scripts stay as they are.
# Needs a finished build.sh run first. Usage: build/whisperer-quick.sh [--no-install | --models-only]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/models/makedark.py" "$OUT/x01mat" "$OUT/extracted/textures/actors/powerarmor/pa_palette_d.dds" "$NEW" bark &
PAINT=$!
python3 -I -W ignore "$REPO/models/writewhisperer2.py" "$OUT/extracted" "$NEW"
wait "$PAINT"
mkdir -p "$OUT/PAX"
cp -r "$NEW/." "$OUT/PAX/"      # everything is made: only now touch the build
[ -n "${1:-}" ] || "$REPO/build/install-mo2.sh"

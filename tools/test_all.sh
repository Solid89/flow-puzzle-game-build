#!/bin/sh
# Checks the levels and plays the game. sh tools/test_all.sh <picture folder>
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d); python3 tools/check_levels.py || exit 1
for p in basics levels:1,2 levels:3 levels:4 levels:5 sizes nogpu; do (timeout 100 node tools/play_test.js "$1" $p >"$T/$p" 2>&1 || echo "FAIL part $p" >>"$T/$p") & done; wait
node tools/play_test.js "$1" speed >"$T/speed" 2>&1   # alone, so the timing is fair
grep -h FAIL "$T"/* && r=1; echo "$(cat "$T"/* | grep -c '^ok') checks passed"; grep -hv '^ok\|FAIL' "$T"/*; exit ${r:-0}

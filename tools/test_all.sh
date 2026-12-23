#!/bin/sh
# Checks the levels and plays the game. sh tools/test_all.sh <picture folder>
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d); python3 tools/check_levels.py || exit 1
# five at a time, longest first
export out=$1 T; printf '%s\n' sound garden stars shelf run:33-37 run:38-42 run:43-46 run:47-49 run:27-32 run:21-26 run:14-20 run:6-13 levels:50 basics levels:1,2 levels:4,5 levels:21 worlds sizes nogpu |
  xargs -P5 -I{} sh -c 's=$(date +%s); timeout 90 node tools/play_test.js "$out" {} >"$T/{}" 2>&1 || echo "FAIL part {}" >>"$T/{}"; echo "$(($(date +%s)-s))s {}" >>"$T/times"'
node tools/play_test.js "$1" speed >"$T/speed" 2>&1   # alone, so the timing is fair
mv "$T/times" "$T.times"; grep -h FAIL "$T"/* && r=1; echo "$(cat "$T"/* | grep -c '^ok') checks passed"; grep -hv '^ok\|FAIL' "$T"/*; exit ${r:-0}

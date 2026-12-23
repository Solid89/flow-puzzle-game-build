#!/bin/sh
# Checks the levels and plays the game. sh tools/test_all.sh <picture folder>
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d); python3 tools/check_levels.py || exit 1; python3 tools/check_worlds.py >"$T.worlds" || { grep -v "OK$" "$T.worlds"; exit 1; }
# four at a time, longest first
export out=$1 T; printf '%s\n' rail cave cave2 sky shop daily sound garden stars shelf run:95-99 run:90-94 run:85-89 run:80-84 run:75-79 run:70-74 run:65-69 run:60-64 run:55-59 run:50-54 run:45-49 run:40-44 run:35-39 run:30-34 run:25-29 run:20-24 run:15-19 run:10-14 levels:100 time basics levels:1,2 levels:4,5 levels:21 worlds sizes nogpu maps $(for w in 4 5 6 7 8 9 10; do echo rule:$w; for a in 1 11 21 31 41 51 61 71 81 91; do echo win:$w:$a-$((a+9)); done; done) $(for a in 1 11 21 31 41 51 61 71 81 91; do echo rails:$a-$((a+9)); echo caves:$a-$((a+9)); done) |
  xargs -P4 -I{} sh -c 's=$(date +%s); case {} in rule*|win*|maps) f=play_worlds;; *) f=play_test;; esac; timeout 150 node tools/$f.js "$out" {} >"$T/{}" 2>&1 || echo "FAIL part {}" >>"$T/{}"; echo "$(($(date +%s)-s))s {}" >>"$T/times"'
node tools/play_test.js "$1" speed >"$T/speed" 2>&1   # alone, so the timing is fair
mv "$T/times" "$T.times"; grep -h FAIL "$T"/* && r=1; echo "$(cat "$T"/* | grep -c '^ok') checks passed"; grep -hv '^ok\|FAIL' "$T"/*; exit ${r:-0}

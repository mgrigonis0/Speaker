#!/bin/bash
# d108 candidate bench: TAG then K=V settings; renders, measures, ranks, clarity
TAG=$1; shift; export D108_TAG=_$TAG; for kv in "$@"; do export "$kv"; done
cd "$(dirname "$0")"
(python3 -I d108_bench.py render female >/dev/null 2>&1 & python3 -I d108_bench.py render male >/dev/null 2>&1 & wait)
python3 -I d108_bench.py align >/dev/null 2>&1; python3 -I d108_bench.py feat >/dev/null 2>&1; python3 -I d108_bench.py events 2>&1 | grep events
python3 -I d108_compare.py 2>&1 | grep measures
python3 -I d108_clarity.py 2>&1 | grep -E "^(male|female) real"

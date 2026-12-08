#!/bin/bash
# sp4: a candidate on the Row subset (men 1, 10, 11, woman 1): render, align, consonant measures
TAG=$1; shift; export D108_TAG=_sp4$TAG; for kv in "$@"; do export "$kv"; done
cd "$(dirname "$0")/../d108"
python3 -I d108_bench.py render ${CAL_ONLY:-male1} >/dev/null 2>&1; python3 -I d108_bench.py align ${CAL_ONLY:-male1} >/dev/null 2>&1
cd ../sp4 && python3 -I cons.py ours_sp4$TAG >/dev/null 2>&1 && python3 -I summ.py ours_today3 ours_sp4$TAG 2>/dev/null | grep -E "${CAL_GREP:-burst}"

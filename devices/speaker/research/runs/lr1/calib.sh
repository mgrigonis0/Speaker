#!/bin/bash
# lr1 T: a candidate on the Row subset (men 1, 10, 11, woman 1): render, align, factors
TAG=$1; shift; export D108_TAG=_lr1$TAG; for kv in "$@"; do export "$kv"; done
cd "$(dirname "$0")/../d108"
python3 -I d108_bench.py render male1 >/dev/null 2>&1; python3 -I d108_bench.py align male1 >/dev/null 2>&1
cd ../lr1 && python3 -I factors.py _lr1$TAG 2>/dev/null | grep -E "${CAL_GREP:-overshoot|preparation|fine}" | sed "s/^/$TAG /"

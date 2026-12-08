#!/bin/bash
# sp2: a candidate on a small Row subset (male1, male10, male11, female1 by the bench's name filter): render, align, measure
TAG=$1; shift; export D108_TAG=_sp2$TAG; for kv in "$@"; do export "$kv"; done
cd "$(dirname "$0")/../d108"
python3 -I d108_bench.py render ${CAL_ONLY:-male1} >/dev/null 2>&1; python3 -I d108_bench.py align ${CAL_ONLY:-male1} >/dev/null 2>&1
cd ../sp2 && python3 -I sg_points.py _sp2$TAG 2>&1 | grep -E "mv_in|ap " 

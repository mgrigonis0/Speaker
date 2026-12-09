#!/bin/bash
# lr2: a candidate on the Row subset (men 1, 10, 11, woman 1): render, align, spectral contrast
TAG=$1; shift; export D108_TAG=_lr2$TAG; for kv in "$@"; do export "$kv"; done
cd "$(dirname "$0")/../d108"
python3 -I d108_bench.py render male1 >/dev/null 2>&1; python3 -I d108_bench.py align male1 >/dev/null 2>&1
cd ../lr2 && python3 -I -c "
import sys, json, glob, numpy as np; sys.argv=['x']; exec(open('ltas.py').read().split('out = {}')[0])
for jf in sorted(glob.glob('/home/claude/data/d108_lr2$TAG/ours_*.json')):
    d = json.load(open(jf)); lt, c = one(d['take']['f'], [q for p in d['phrases'] for q in p['ph']]); print('$TAG', d['take']['singer'], 'contrast %.2f' % c)
" 2>/dev/null

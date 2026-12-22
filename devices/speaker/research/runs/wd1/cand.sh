#!/bin/sh
# wd1: render the trying lines with a candidate's settings. cand.sh TAG "NAME=V NAME=V" [KEYS]
T=$1; H=$(cd "$(dirname "$0")" && pwd); O=/home/claude/data/wd1_$T; mkdir -p $O; export OMP_NUM_THREADS=1 $2
for k in ${3:-d1 d2 d3 d4 d5 d6}; do for s in male female; do [ -f $O/${s}_$k.wav ] || echo $s $k; done; done | xargs -r -P4 -L1 sh -c 'python3 '$H'/render.py $0 $1 '$O'/$0_$1.wav 2>&1 | tail -1'

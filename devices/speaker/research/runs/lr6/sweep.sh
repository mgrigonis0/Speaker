#!/bin/bash
# lr6 sweep: TAG SEX then K=V settings -> /tmp/lr6_TAG.npy (+ plan) and the gap table vs the real singers
TAG=$1; SEX=$2; shift 2; for kv in "$@"; do export "$kv"; done
cd /home/claude/speaker/devices/speaker/prototype
OUT=/tmp/lr6_$TAG.npy V2_BODY=$SEX python3 /home/claude/speaker/devices/speaker/research/runs/lr6/render_line.py >/dev/null 2>&1
cd - >/dev/null; echo "== $TAG $*"; python3 -I gaps.py /tmp/lr6_$TAG.npy $SEX | tail -5

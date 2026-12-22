#!/bin/sh
# lr8: ours on SINGER's own note pitches and starts (today's defaults), and the engine itself on the singer's fine pitch and loudness
S=$1; H=$(cd "$(dirname "$0")" && pwd)
COPY=f0,pl python3 "$H/../lr1/copy_synth.py" $S /home/claude/data/lr8/${S}_direct.wav && mv /home/claude/data/lr8/${S}_direct_today.wav /home/claude/data/lr8/${S}_ours.wav

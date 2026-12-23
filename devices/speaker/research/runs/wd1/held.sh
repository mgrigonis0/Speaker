#!/bin/sh
# wd2: a search's best point on lines it never saw. held.sh TAG BEST.json|- "KEYS"      renders her (SEX=female) to wd1_TAG with base2 (and the point), four at a time
cd "$(dirname "$0")"; S=${SEX:-female}; O=/home/claude/data/wd1_$1; mkdir -p $O; B=${BASEF:-base2.txt}
if [ "$2" = - ]; then E=$(cat $B); else E=$(python3 pack.py $S $B $2 $1); fi
i=0; for w in 1 2 3 4; do L=$(echo $3 | tr ' ' '\n' | awk "NR%4==$i" | tr '\n' ' '); i=$((i+1)); [ -n "$L" ] && env OMP_NUM_THREADS=1 $E python3 multi.py $S $O $L & done; wait

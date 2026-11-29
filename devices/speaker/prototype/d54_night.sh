#!/bin/bash
# d54 night run (resumable; rerun after any stop): pass 1's held-out test -> pass 2 training on 80 fresh lines ->
# pass 2's held-out test (each change alone) -> scores. Every stage skips what is already done.
cd "$(dirname "$0")"
export D54_TMP=/tmp/claude-0/-home-claude/00ed067c-b60a-53c4-9149-ed19df44975f/scratchpad SUITE_SET=3
while pgrep -f "d54_heldout.py|asr_lp.py D51G|d39_click.py D53K D54C$" >/dev/null; do sleep 30; done
L=../research/runs/asr
if [ ! -f $L/D54_tin_stop_vd_lp.json ]; then
  nice python3 -u d54_heldout.py 2>&1 | grep -v Warning | tail -3
  python3 asr_lp.py D51G D53K D54C D54_hold_stop_vl D54_hold_stop_vd D54_hold_fric D54_tin_stop_vd 2>&1 | grep -v Warn | tail -9
fi
echo "== pass 2 $(date +%H:%M)"
nice python3 -u d54_cbrain2.py 2>&1 | grep -v -i "warn\|weights"
grep -q '"best"' ../research/runs/d54/cbrain2.json && python3 -c "import json,sys;J=json.load(open('../research/runs/d54/cbrain2.json'));sys.exit(0 if any(r.get('done') and r['group']=='h' and r['kind']=='tin' for r in J['log']) else 1)" || exit 1
echo "== pass 2 held-out $(date +%H:%M)"
TAGS=$(nice python3 -u d54_heldout.py cbrain2.json D54P2 2>&1 | tail -1)
python3 asr_lp.py D53K $TAGS 2>&1 | grep -v Warn | tail -12
python3 d39_click.py D53K D54C $TAGS 2>&1 | tail -12
echo "== night done $(date +%H:%M)"

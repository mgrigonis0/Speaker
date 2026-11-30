#!/bin/bash
# d57: render + score the 22 suite lines for TAG with the given env (K=V ...): Whisper, smooth clarity, clicks, releases
TAG=$1; shift
env SUITE_SET=3 "$@" nice python3 d46_rend.py $TAG >/dev/null 2>&1
env SUITE_SET=3 "$@" python3 asr_suite.py $TAG --norender >/dev/null 2>&1
python3 asr_lp.py $TAG >/dev/null 2>&1
python3 -c "import json;print('$TAG whisper %.3f' % json.load(open('../research/runs/asr/$TAG.json'))['mean'])"
python3 -c "import json,numpy as np;d=json.load(open('../research/runs/asr/${TAG}_lp.json'));print('$TAG smooth %.3f' % np.mean([v for v in d.values() if isinstance(v,float)]))"
python3 d39_click.py $TAG 2>&1 | tail -1
python3 d57_rel.py ours:$TAG 2>&1 | tail -3

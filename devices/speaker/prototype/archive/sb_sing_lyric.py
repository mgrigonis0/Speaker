"""Stage B(a): sing the user's test phrase ("Ah, the moon's gazing over the horizon", C# minor) with the Story-model
articulator. Writes renders/sb_a_lyric_<P0>.mp3 and a short report (cents per note, clicks per note).
Usage (from prototype/): python3 sb_sing_lyric.py [P0]"""
import sys, os, subprocess, json; sys.path.insert(0, '.')
import numpy as np
import singer as S, articulate as AR, s3g_soft as Q
from s2z_render import events
P0 = float(sys.argv[1]) if len(sys.argv) > 1 else 5.7
art = AR.build(AR.LYRIC, S.CPS)
y, log = S.sing(None, P0=P0, art=art)
notes = [(m, d, v) for (m, d), v in zip(art['notes'], art['note_vowels'])]
r = Q.report(y, notes, f'lyric P0 {P0}')
name = f'sb_a_lyric_{P0:g}'; d = os.path.join(S.HERE, '..', 'renders')
S.save(y, name + '.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, name + '.wav'), '-b:a', '160k', os.path.join(d, name + '.mp3')], check=True)
os.remove(os.path.join(d, name + '.wav'))
json.dump(dict(cents=[float(c) for c in r['cents']], snap=float(r['snap']), events=len(events(y)), Pn=[float(p) for p in log['Pn']]),
          open(os.path.join(d, name + '.json'), 'w'), indent=1)
print('done', name)

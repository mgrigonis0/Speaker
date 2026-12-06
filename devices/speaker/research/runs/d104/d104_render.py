"""d104: ours sings a phrase with given syllable notes and (optionally) a pitch line, today's defaults. Run in prototype/.
    python3 d104_render.py JOB.json OUT.npz      JOB: {text, notes: [[midi, dur], ...], f0: null | {t0, dt, hz: [...]}}
f0: the real pitch line, sampled every dt s from plan time t0 (unvoiced gaps already filled); ours reads it at its own
control frames. OUT: y, sr, the audio offset of plan time 0 (the breath in before the phrase), note starts, events."""
import sys, json
import numpy as np
sys.path.insert(0, '.')
import cfg, voice, score as SC, v2

job = json.load(open(sys.argv[1]))
M = voice.plan(job['text'], [tuple(n) for n in job['notes']])
f0 = None
if job.get('f0'):
    art = SC.body_geometry(M); nf = len(art['lens']); tt = np.arange(nf) / v2.CPS
    g = job['f0']; tg = g['t0'] + g['dt'] * np.arange(len(g['hz']))
    f0 = np.interp(tt, tg, np.asarray(g['hz'], float))
y, sr, art = voice.sing_motor(M, f0=f0)
y = np.nan_to_num(np.asarray(y, float))
nf = len(art['lens']); off = len(y) / sr - nf / v2.CPS
starts = np.r_[0, np.cumsum([d for m, d in art['notes']])]
ev = [[e[0], e[1], float(e[2]), float(e[3])] for e in art['events']]
np.savez(sys.argv[2], y=y, sr=sr, off=off, starts=starts, events=json.dumps(ev))
print('ok', len(y) / sr)

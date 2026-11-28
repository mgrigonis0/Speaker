"""d48: the engine's own traces through a suite line (default m0, "its fleece"): glottal area / flow, the abduction command, the narrowest
oral section and where it is, per control frame -> research/runs/d48/its_<tag>.npz.   ENV.. python3 d48_its.py TAG"""
import os, sys, numpy as np
os.environ.setdefault('SUITE_SET', '3')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr_suite as S, line_probe as LP, v2
tag = sys.argv[1]; key = sys.argv[2] if len(sys.argv) > 2 else 'm0'; T_, N_ = S.SUITE[key]
import lyrics as LY, score as SC
v2.TRACE = 1
sy = LY.parse(T_, N_); art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS; tt = np.arange(nf) / cps
f0 = SC.note_f0_2(art['notes'], nf, cps, art.get('vowel_targets')) if SC.F0SHAPE2 else SC.note_f0(art['notes'], art['events'], nf, cps, art.get('_sylls'))
t = sum(d for _, d in art['notes'])
N = int(nf / cps * v2.FS)
hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N, t_voice=art.get('t_voice'))
v2.LAB_SPANS = [(a, b) for k_, ph, a, b, p in art['events'] if ph in ('f', 'v')]
go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                        teeth=art['teeth'], holds=hv, releases=art.get('releases'))
fv = SC.vibrato(f0, art['notes'], cps); fv = SC.organic_pitch(fv, art['notes'], art['vowel_targets'], cps)
cmd = SC.pitch_command(fv, areas, art['lens'], cps)
(y, ug, ag), _ = SC.ear(go, cmd, fv, tt < t, cps, 400.0)
sr = 44100
out = os.path.join(HERE, '..', 'research', 'runs', 'd48'); os.makedirs(out, exist_ok=True)
A = areas
np.savez(os.path.join(out, ('its_%s.npz' % tag) if key == 'm0' else ('%s_%s.npz' % (key, tag))), y=np.asarray(y, float), sr=sr, aopen=A, addu=np.asarray(art['addu'], float),
         lens=np.asarray(art['lens'], float), vp=np.asarray(art['vp'], float), cps=cps, fs=v2.FS, f0=fv,
         ug=np.asarray(ug, float), ag=np.asarray(ag, float), tr=np.asarray(v2.LAST_TRACE, float), teeth=np.asarray(art['teeth'], float))
print('ok', A.shape, v2.CPS, v2.FS)

"""Render a phrase from ARPAbet with timing and pitch taken from a recording.
   OUT=... python3 sing.py orig.wav t0 t1 'vowel onsets in the recording' """
import os, sys, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/speaker/devices/speaker/prototype')
import cfg, lyrics as LY, score as SC, v2, parselmouth
from scipy.io import wavfile
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); von = [float(v) for v in sys.argv[4].split()]
TEXT = os.environ.get('TEXT', 'Sveikas[S V EY1 K AH0 S] Lukai[L UW1 K EY0] kaip[K EY1 P] tau[T AW1] sekas[S AA1 K AA0 S]')
end_ = float(os.environ.get('END', '2.85'))
x, sr = sf.read(src); x = x.mean(1) if x.ndim > 1 else x
p = parselmouth.Sound(x[int(t0 * sr):int(t1 * sr)], sr).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=220)
pt = np.array(p.xs()) + t0; pf = p.selected_array['frequency']; ok = pf > 0
pc = np.interp(pt, pt[ok], 12 * np.log2(pf[ok] / 440) + 69)          # midi, bridged over the unvoiced parts
k = 5; pc = np.convolve(np.r_[np.full(k, pc[0]), pc, np.full(k, pc[-1])], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
# notes: one per syllable, vowel onset to vowel onset; the last to the phrase's end
dur = list(np.diff(von)) + [end_ - von[-1]]
mid = [float(np.median(pc[(pt >= a) & (pt < a + d)])) for a, d in zip(von, dur)]
notes = [(m, d) for m, d in zip(mid, dur)]
sy = LY.parse(TEXT, [(round(m), d) for m, d in notes])
art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS; tt = np.arange(nf) / cps
import d44_corpus as C
PH = C.plan_phones(art['vowel_targets'], art['events'], nf / cps)
print([(p, round(a, 3)) for a, b, p in PH])
pv = [a for a, b, p in PH if p in ('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax'.split())][:len(von)]
print('plan vowel onsets', np.round(pv, 3), 'recording', von)
# the recording's time for each render frame: piecewise linear through the vowel onsets
tr = np.interp(tt, pv, von, left=None, right=None)
tr = np.where(tt < pv[0], von[0] + (tt - pv[0]), np.where(tt > pv[-1], von[-1] + (tt - pv[-1]), tr))
f0 = 440.0 * 2 ** ((np.interp(tr, pt, pc) - 69) / 12)
N = int(nf / cps * v2.FS)
hv = [(a, b) for k_, ph, a, b, P in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N, t_voice=art.get('t_voice'))
v2.LAB_SPANS = [(a, b) for k_, ph, a, b, P in art['events'] if ph in ('f', 'v')]
go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                        teeth=art['teeth'], holds=hv, releases=art.get('releases'))
cmd = SC.pitch_command(f0, areas, art['lens'], cps)
(y, ug, ag), _ = SC.ear(go, cmd, f0, tt < tt[-1] - 0.05, cps, 400.0)
y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
out = os.environ.get('OUT', 'out.wav'); wavfile.write(out, int(getattr(v2, 'SR', 44100)), (y * 32767).astype(np.int16))
print('notes', [(round(m, 1), round(d, 3)) for m, d in notes], 'first vowel at', pv[0], 'len', len(y) / 44100)

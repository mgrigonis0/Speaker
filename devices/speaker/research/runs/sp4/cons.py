"""sp4: consonants measured the same way on speech (sp1's 80 readers), real singers (VocalSet Row, d105 alignment) and
ours (the Row bench, d108 alignment). Everything from WORLD at 24 kHz, 5 ms: band energies from the spectral envelope,
voicing from f0. The aligner's 20 ms boundaries are refined to acoustic landmarks (as d105): the vowel's exit = the
steepest fall of 0.5-4 kHz energy within 40 ms of the boundary, the next vowel's entry = the steepest rise.
Per consonant between two vowels (V C V; clusters measured whole):
  dur        exit -> entry (ms)
  stops      closure (ms: energy within 6 dB of the gap's floor), burst (2-8 kHz rise at the release, dB re the next
             vowel's 0.5-4 kHz), VOT (release -> voicing, ms)
  fricatives noise level (2-8 kHz in the middle, dB re the next vowel's 0.5-4 kHz), centroid (1-11 kHz, Hz), rise and
             fall time of the noise (10-90 %, ms)
  nasals, liquids, glides: the middle's 0.5-4 kHz level re the next vowel (dB)
    python3 -I cons.py speech|real|ours[TAG]  -> /home/claude/data/sp4/<set>.pkl"""
import os, sys, json, glob, pickle
import numpy as np
import pyworld as pw
FS = 24000; FFT = pw.get_cheaptrick_fft_size(FS); FR = np.fft.rfftfreq(FFT, 1 / FS); FP = 0.005
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
CLS = {**{p: 'stop' for p in 'P B T D K G'.split()}, **{p: 'fric' for p in 'F V TH DH S Z SH ZH HH'.split()},
       **{p: 'affr' for p in ['CH', 'JH']}, **{p: 'nasal' for p in ['M', 'N', 'NG']}, **{p: 'liquid' for p in ['L', 'R']},
       **{p: 'glide' for p in ['W', 'Y']}}
OUT = '/home/claude/data/sp4'; os.makedirs(OUT, exist_ok=True)


def bands(sp):
    P = 10 * np.log10(sp + 1e-20)
    def b(lo, hi):
        m = (FR >= lo) & (FR < hi); return 10 * np.log10(np.mean(sp[:, m], 1) + 1e-20)
    lo = b(500, 4000); hi = b(2000, 8000); tot = b(100, 8000)
    w = sp[:, (FR >= 1000) & (FR < 11000)]; cen = (w * FR[(FR >= 1000) & (FR < 11000)]).sum(1) / (w.sum(1) + 1e-20)
    return lo, hi, tot, cen


def smooth(x, k=3): return np.convolve(x, np.ones(k) / k, 'same')


def landmark(sig, t, kind, n):
    """steepest fall (kind -1) or rise (+1) of sig within 40 ms of frame t"""
    a, b = max(1, t - 8), min(n - 1, t + 9)
    if b - a < 2: return t
    d = np.diff(smooth(sig))[a - 1:b - 1] * kind; return a + int(np.argmax(d))


def measure(lo, hi, tot, cen, voiced, ph):
    """ph: [(phone, start s, end s)]; -> list of dicts"""
    n = len(lo); out = []
    for i in range(1, len(ph) - 1):
        if ph[i][0] in VOW or ph[i][0] not in CLS: continue
        # the consonant run: from this one to the next vowel; previous must be a vowel and this the run's first
        if ph[i - 1][0] not in VOW: continue
        j = i
        while j < len(ph) and ph[j][0] not in VOW and ph[j][0] in CLS: j += 1
        if j >= len(ph) or ph[j][0] not in VOW: continue
        t0 = landmark(lo, int(ph[i][1] / FP), -1, n); t1 = landmark(lo, int(ph[j][1] / FP), +1, n)
        if t1 - t0 < 2: continue
        v2 = slice(t1, min(n, t1 + max(4, int((ph[j][2] - ph[j][1]) / FP / 2))))
        ref = float(np.median(lo[v2]))
        r = dict(ph=' '.join(p[0] for p in ph[i:j]), cls=CLS[ph[i][0]] if j == i + 1 else 'cluster', dur=(t1 - t0) * FP * 1000)
        mid = slice(t0 + (t1 - t0) // 4, t1 - (t1 - t0) // 4 + 1)
        c = r['cls']
        if c == 'stop':
            seg = tot[t0:t1]; fl = seg.min(); clo = (seg < fl + 6).sum() * FP * 1000
            # the burst: a release is brighter than what follows it; the most the 2-8 kHz band stands over the 0.5-4 kHz
            # band between the closure's floor and 25 ms into the vowel (dB; a smooth onset stays negative)
            k0 = t0 + int(np.argmin(seg)); win = slice(k0, min(n, t1 + 5))
            r.update(closure=clo, burst=float(np.max(hi[win] - lo[win])), voiced=ph[i][0] in 'BDG')
        if c in ('fric', 'affr'):
            m = hi[mid]; r.update(noise=float(np.median(m) - ref), centroid=float(np.median(cen[mid])))
            seg = hi[t0:t1]; lo_, hi_ = np.percentile(seg, 5), np.percentile(seg, 95); rng = hi_ - lo_
            if rng > 3:
                a10, a90 = lo_ + 0.1 * rng, lo_ + 0.9 * rng; k = int(np.argmax(seg))
                up = seg[:k + 1]; dn = seg[k:]
                r['rise'] = float((np.argmax(up >= a90) - np.argmax(up >= a10)) * FP * 1000) if (up >= a10).any() else np.nan
                r['fall'] = float((np.argmax(dn <= a10) - np.argmax(dn <= a90)) * FP * 1000) if (dn <= a10).any() else np.nan
        if c in ('nasal', 'liquid', 'glide'):
            r['level'] = float(np.median(lo[mid]) - ref)
        out.append(r)
    return out


def world(y, sr):
    from scipy.signal import resample_poly
    if y.ndim > 1: y = y.mean(1)
    if sr != FS: y = resample_poly(y, FS, sr)
    y = y.astype(np.float64)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0)
    return f0, pw.cheaptrick(y, f0, t, FS)


def run_speech(per_spk=12):
    import random
    random.seed(0); files = sorted(glob.glob('/home/claude/data/sp/feat/*.npz')); by = {}
    for f in files: by.setdefault(f.split('/')[-1].split('_')[0], []).append(f)
    D = pickle.load(open('/home/claude/data/sp/train.pkl', 'rb')); sex = dict(zip(D['spk'], D['sex']))
    R = []
    for spk, fs in by.items():
        if sex.get(spk) is None: continue
        for f in random.sample(fs, min(per_spk, len(fs))):
            d = np.load(f); seg = json.loads(str(d['seg']))
            sp = pw.decode_spectral_envelope(d['mgc'].astype(np.float64), FS, FFT)
            lo, hi, tot, cen = bands(sp)
            ph = [(q['p'], q['s'], q['e']) for q in seg if q['p'] != 'pau']
            for r in measure(lo, hi, tot, cen, d['f0'] > 0, ph): r.update(spk=spk, sex=sex[spk]); R.append(r)
    return R


def run_audio(pairs):
    import soundfile as sf
    R = []
    for wav, phl, spk, sex in pairs:
        y, sr = sf.read(wav); f0, sp = world(y, sr); lo, hi, tot, cen = bands(sp)
        ph = [(q[0], q[2], q[3]) for q in phl]
        for r in measure(lo, hi, tot, cen, f0 > 0, ph): r.update(spk=spk, sex=sex); R.append(r)
    return R


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'speech':
        R = run_speech()
    elif what == 'real':
        P = []
        for f in sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')):
            d = json.load(open(f))
            if d['phrases']:
                s = d['take']['singer']; P.append((d['take']['f'], [q for p in d['phrases'] for q in p['ph']], s, 'female' if s.startswith('female') else 'male'))
        R = run_audio(P)
    else:
        tag = what[4:]; P = []
        for f in sorted(glob.glob('/home/claude/data/d108%s/ours_*.json' % tag)):
            d = json.load(open(f))
            if d['phrases']:
                s = d['take']['singer'][5:]; P.append((d['take']['f'], [q for p in d['phrases'] for q in p['ph']], s, 'female' if s.startswith('female') else 'male'))
        R = run_audio(P)
    pickle.dump(R, open('%s/%s.pkl' % (OUT, what), 'wb')); print(what, len(R), 'consonants')

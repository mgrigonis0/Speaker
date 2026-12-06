"""d104: the standard sound analysis (RULEBOOK, user 2026-12-07): ours sings the same phrase as a real singer (same
words, the real pitch line, the same timing), the two are aligned sound by sound, and the spectrum is compared over time
in fine detail (1/12 octave, every 5 ms). No averages over whole recordings.
    python3 -I d104_compare.py NAME          (NAME in PHRASES) -> NAME.npz, NAME_pair.wav (real | ours), NAME_diffs.txt
Timing: both recordings are aligned letter by letter to the same text (ctc_align.py, wav2vec2 forced alignment); the
real syllable lengths set ours, ours is re-rendered until its syllable lengths match (3 passes), and ours is mapped onto
real time piecewise between matching letters. Ours sings the real pitch line (voice.sing_motor f0)."""
import os, sys, json, subprocess
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, HERE)
A = '/home/claude/data/lmssd/LM-SSD/audio/'
# name: (take, rough start, rough end, words, our body, Whisper word file)
PHRASES = {
    'w4F': (A + 'SSD056_CC_CM_C0_4F_T2.wav', 49.55, 56.6, 'would you lie with me and just forget the world', 'female', 'w_4F.json'),
    'm1M': (A + 'SSD002_AA_CM_C0_1M_T2.wav', 27.9, 36.8, 'where everything seemed so easy with you', 'male', 'w_SSD002_AA_CM_C0_1M_T2.json'),
}
SR = 44100; HOP = 220; WIN = 1024                    # 5 ms hop, 23 ms window
F12 = 80 * 2 ** (np.arange(0, np.log2(11000 / 80) * 12 + 1) / 12)


def band(P, fr, cents, w):
    df = fr[1] - fr[0]; out = []
    for c in cents:
        lo, hi = c * 2 ** (-w / 2), c * 2 ** (w / 2); m = (fr >= lo) & (fr < hi)
        dens = P[..., m].mean(-1) if m.any() else P[..., int(np.argmin(np.abs(fr - c)))]
        out.append(dens * (hi - lo) / df)
    return np.array(out).T


def spec(y):
    """1/12-octave band levels (dB), one row per 5 ms"""
    y = np.r_[np.zeros(WIN // 2), y, np.zeros(WIN // 2)]; n = 1 + (len(y) - WIN) // HOP
    fr_ = np.lib.stride_tricks.as_strided(y, (n, WIN), (y.strides[0] * HOP, y.strides[0])) * np.hanning(WIN)
    P = np.abs(np.fft.rfft(fr_, axis=1)) ** 2; fr = np.fft.rfftfreq(WIN, 1 / SR)
    return 10 * np.log10(band(P, fr, F12, 1 / 12) + 1e-12)


def trim(y, db=-40, pad=0.06):
    e = np.convolve(y ** 2, np.ones(441) / 441, 'same'); e = 10 * np.log10(e + 1e-20); m = np.where(e > e.max() + db)[0]
    a, b = max(0, m[0] - int(pad * SR)), min(len(y), m[-1] + int(pad * SR)); return a, b


def real_f0(y, fl, ce):
    import parselmouth
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=fl, pitch_ceiling=ce)
    t = p.xs(); f = p.selected_array['frequency']; v = f > 0
    return t, f, v


def render(text, notes, f0job, tag):
    jf = '/tmp/d104_%s.json' % tag; of = '/tmp/d104_%s.npz' % tag
    json.dump(dict(text=text, notes=notes, f0=f0job), open(jf, 'w'))
    env = dict(os.environ, V2_BODY=BODY)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'd104_render.py'), jf, of], cwd=PROTO, env=env, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); raise SystemExit('render failed')
    return dict(np.load(of, allow_pickle=True))


def main(name):
    global BODY
    fn, t0, t1, text, BODY, wj = PHRASES[name]
    import lyrics as LY
    toks = LY._tokens(text); nsy = [len(LY.syllabify(LY.pron(w))) for w in toks]
    sr, x = wavfile.read(fn); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    seg = x[int(t0 * sr):int(t1 * sr)]; seg = seg / np.abs(seg).max()
    a, b = trim(seg); yr = seg[a:b]; r0 = t0 + a / SR
    fl, ce = (120, 900) if BODY == 'female' else (70, 500)
    ft, ff, fv = real_f0(yr, fl, ce)
    hz = np.interp(ft, ft[fv], ff[fv]); grid = np.arange(0, len(yr) / SR, 0.01); hzg = np.interp(grid, ft, hz)
    import ctc_align as CA
    Sr = spec(yr); text_w = text.split()
    def word_spans(lets):
        """letters -> per word (first letter start, its letters)"""
        out, cur = [], []
        for c, s0, s1 in lets + [['|', None, None]]:
            if c == '|':
                out.append(cur); cur = []
            else: cur.append((c, s0))
        return out
    def syl_starts(lets):
        """syllable starts from the letters: each word's first letter, then the consonant before each later vowel group"""
        st = []
        for w, k in zip(word_spans(lets), nsy):
            sp = ''.join(c for c, _ in w).lower(); ts = [t for _, t in w]
            grp = [i for i in range(len(sp)) if sp[i] in 'aeiouy' and (i == 0 or sp[i - 1] not in 'aeiouy')]
            if len(grp) > k and sp.endswith('e'): grp = grp[:k] if grp[-1] == len(sp) - 1 else grp
            if len(grp) == k:
                st += [ts[0]] + [ts[max(g - 1, 0)] for g in grp[1:]]
            else:
                st += list(np.linspace(ts[0], ts[-1], k + 1)[:-1])
        return np.array(st)
    LR = CA.align(yr, SR, text); Sreal = syl_starts(LR)
    end_r = len(yr) / SR
    tgt = np.diff(np.r_[Sreal, end_r])
    def midi(s, e):
        m = (ft >= s) & (ft < e) & fv
        return float(69 + 12 * np.log2(np.median(ff[m]) / 440)) if m.sum() > 2 else float(69 + 12 * np.log2(np.median(ff[fv]) / 440))
    d = tgt.copy(); S = Sreal
    f0job = dict(t0=float(-Sreal[0]), dt=0.01, hz=[float(h) for h in hzg])
    for it in range(3):
        notes = [[round(midi(S[i], np.r_[S, end_r][i + 1]), 2), round(float(max(d[i], 0.08)), 3)] for i in range(len(d))]
        R = render(text, notes, f0job, name)
        yo = R['y'] / (np.abs(R['y']).max() + 1e-12)
        LO = CA.align(yo, SR, text); So_ = syl_starts(LO)
        got = np.diff(np.r_[So_, LO[-1][2]]); want = np.diff(np.r_[Sreal, LR[-1][2]])
        print(name, 'pass', it, 'syllable length error max %.3f s, median %.3f s' % (np.abs(got - want).max(), np.median(np.abs(got - want))), flush=True)
        d = d * np.clip(want / np.maximum(got, 0.03), 0.5, 2.0)
    # the warp: ours letter starts -> real letter starts (monotone, piecewise linear)
    to_ = np.array([l[1] for l in LO]); tr_ = np.array([l[1] for l in LR])
    to_ = np.r_[0, to_, len(yo) / SR]; tr_ = np.r_[max(0, tr_[0] - to_[1]), tr_, end_r]
    to_ = np.maximum.accumulate(to_); tr_ = np.maximum.accumulate(tr_)
    o2r = lambda t: np.interp(t, to_, tr_); r2o = lambda t: np.interp(t, tr_, to_)
    So = spec(yo); oa = 0
    jo = np.clip(np.round(r2o(np.arange(len(Sr)) * HOP / SR) * SR / HOP).astype(int), 0, len(So) - 1)
    Sow = So[jo]
    ref = lambda Sx: np.percentile(10 * np.log10((10 ** (Sx / 10)).sum(1) + 1e-12), 95)
    Lr, Lo = Sr - ref(Sr), Sow - ref(So)
    ev = json.loads(str(R['events'])); offo = float(R['off'])
    # segments: our consonants (events) and the vowels between them, in real time
    sy = [s for w in toks for s in LY.syllabify(LY.pron(w))]
    cons = sorted([(e[2] + offo, e[3] + offo, e[1]) for e in ev if e[3] > e[2]])
    segs = []; tcur = float(R['starts'][0]) + offo
    for c0, c1, ph in cons + [(float(R['starts'][-1]) + offo, None, None)]:
        if c0 - tcur > 0.04:
            k = int(np.clip(np.searchsorted(R['starts'] + offo, (tcur + c0) / 2) - 1, 0, len(sy) - 1))
            segs.append((tcur, c0, '-'.join(sy[k][1]).lower()))
        if ph is None: break
        segs.append((c0, c1, ph)); tcur = max(tcur, c1)
    segr = [(float(o2r(s0)), float(o2r(s1)), lab) for s0, s1, lab in segs]
    # name the differences: per segment, ours - real by 1/12-octave band, regions >= 1/3 octave beyond 6 dB
    out = []
    for s0, s1, lab in segr:
        i0, i1 = int(s0 * SR / HOP), max(int(s1 * SR / HOP), int(s0 * SR / HOP) + 1)
        r_, o_ = Lr[i0:i1].mean(0), Lo[i0:i1].mean(0); dd = np.convolve(o_ - r_, np.ones(3) / 3, 'same')
        ok = r_ > r_.max() - 45
        for sgn in (1, -1):
            m = (sgn * dd >= 6) & ok; k = 0
            while k < len(m):
                if m[k]:
                    e = k
                    while e < len(m) and m[e]: e += 1
                    if e - k >= 4: out.append((lab, s0, s1, F12[k], F12[e - 1], float(dd[k:e].mean())))
                    k = e
                else: k += 1
    with open(os.path.join(HERE, name + '_diffs.txt'), 'w') as f:
        f.write('sound  real time (s)  band (Hz)  ours - real (dB, mean in the band and the sound)\n')
        for lab, s0, s1, lo, hi, v in out:
            f.write('%-5s %5.2f-%5.2f  %5.0f-%5.0f  %+5.1f\n' % (lab, s0, s1, lo, hi, v))
    np.savez(os.path.join(HERE, name + '.npz'), Lr=Lr, Lo=Lo, F12=F12, hop=HOP / SR, segs=json.dumps(segr),
             S=Sreal, letters_real=json.dumps(LR), letters_ours=json.dumps(LO), ft=ft, ff=np.where(fv, ff, np.nan))
    g = np.zeros(int(0.7 * SR)); pair = np.r_[yr / np.abs(yr).max(), g, yo / np.abs(yo).max()] * 0.6
    wavfile.write(os.path.join(HERE, name + '_pair.wav'), SR, (pair * 32767).astype(np.int16))
    print(name, 'segments', len(segr), 'named differences', len(out), 'real %.2f s, ours %.2f s' % (len(yr) / SR, len(yo) / SR))


if __name__ == '__main__':
    main(sys.argv[1])

"""R41 (2026-11-09): the human bench. Our engine (v2) sings a phrase a real man sang (NUS-48E), with his phones, his phone times
and his pitch; the two are compared phone by phone. User 18:08: measure how much the engine recreates what a human says.

    python3 human_bench.py render <SINGER>_sing_<song> <phrase index> [tag]
    python3 human_bench.py table                      (all renders on disk vs both men)
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
NUS_LAB = os.environ.get('NUS_DIR', '/home/claude/data/nus')
NUS_WAV = os.environ.get('NUS_WAV', '/home/claude/data/nus_wav')
REN = os.path.join(HERE, '..', 'renders')
LEAD = 0.40          # s of breath before the phrase's first phone (v2 lung onset 0.45 s, raised cosine; voice from ~0.3 s)
TAG = os.environ.get('HB_TAG', 'r41')
PITCH_FIX = os.environ.get('HB_PITCHFIX', '1') == '1'
EAR = os.environ.get('HB_EAR', '1') == '1'
P0 = float(os.environ.get('HB_P0', '5.7'))   # lung pressure, cmH2O, of bench renders (P2 scan, 2026-11-11; 5.7 = the plan's speech level)
PAIRS = {'05': ('JLEE', 'VKOW'), '11': ('JLEE', 'VKOW'), '15': ('JLEE', 'JTAN'), '20': ('JTAN', 'VKOW')}
# plan step 1b (2026-11-11): the NUS women on the same four songs, two per song (the woman-to-woman reference). A woman's
# phrase is compared with the other woman of her song; her pitch is tracked up to 800 Hz (the men's 400 would cut her notes)
WOMEN = {'ADIZ', 'MCUR', 'MPOL', 'MPUR', 'NJAT', 'PMAR'}
PAIRS_W = {'05': ('PMAR', 'MPOL'), '11': ('PMAR', 'MPOL'), '15': ('PMAR', 'NJAT'), '20': ('NJAT', 'MPOL')}


def f0_hi(name):
    return 800 if name.split('_')[0] in WOMEN else 400


def labels(name):
    return [(float(a), float(b), p) for a, b, p in (l.split() for l in open(os.path.join(NUS_LAB, name + '.txt')) if l.strip())]


def phrases(name):
    """phone runs between silences: [(t0, t1, [(a, b, p)])]"""
    out, cur = [], []
    for a, b, p in labels(name):
        if p == 'sil':
            if cur: out.append((cur[0][0], cur[-1][1], cur))
            cur = []
        elif p != 'sp' and b > a:
            cur.append((a, b, p))
    if cur: out.append((cur[0][0], cur[-1][1], cur))
    return out


# stage 1 batch C (2026-11-10): where inside a man's stop label the release falls (fit men KENN SAMF ZHIY, burst detector
# checked on our own renders, + 0.03 for its bias; research/runs/stage1/note.md). The label holds closure AND release /
# aspiration; the closure is mapped to the first fraction only. HB_RELFRAC=0 restores the old mapping (closure = label).
REL_FRAC = dict(B=0.85, D=0.77, G=0.68, P=0.78, T=0.54, K=0.60)
RELFRAC = os.environ.get('HB_RELFRAC', '1') == '1'
# a1 (2026-11-13, runs/a1): HB_RELTOK=1 takes each stop's release from the singer's own burst, as the phones' times and the
# pitch are taken from him: the largest 6 ms rise of his 2-8 kHz level inside the label (detector C of a1_probe.py; on our
# own renders, where the release is known, it reads 3 ms early: median -3.8 ms p t k, -1.7 b d g, 50 of 60 within 6 ms), plus
# that 3 ms (REL_BIAS, measured). REL_FRAC came from three other men and releases the bench men's p 35 ms, t 16 ms, d ~15 ms
# late in the median (|error| 20 ms per token). Default 0 = REL_FRAC, as before; typed text has no singer and keeps a rule.
RELTOK = os.environ.get('HB_RELTOK', '0') == '1'
REL_BIAS = 0.003
_REL = {}


def releases(name, idx):
    """{index in the phrase's seg: the singer's release time (label clock)} for p t k of >= 30 ms"""
    if (name, idx) in _REL: return _REL[(name, idx)]
    from scipy.signal import stft
    t0, t1, seg = phrases(name)[idx]
    sr, x = read_wav(os.path.join(NUS_WAV, name + '.wav'))
    i0 = max(0, int((t0 - 0.2) * sr)); xs = x[i0:int((t1 + 0.3) * sr)]
    nper = int(0.008 * sr); hop = int(0.002 * sr)
    f, t, Z = stft(xs, sr, nperseg=nper, noverlap=nper - hop, boundary=None, padded=False)
    br = (np.abs(Z[(f >= 2000) & (f < 8000)]) ** 2).sum(0) + 1e-20; t = t + i0 / sr
    out = {}
    for k, (a, b, p) in enumerate(seg):
        if p.upper() not in ('P', 'T', 'K') or b - a < 0.03: continue      # b d g keep REL_FRAC: their burst is weak and this
        m = (t >= a) & (t < b + 0.005)                                      # detector fires before the hold's quietest point (9 of 21 d)
        if m.sum() < 8: continue
        tt = t[m]; L = 10 * np.log10(np.convolve(br[m], np.ones(3) / 3, 'same'))
        d = L[3:] - L[:-3]
        out[k] = float(min(max(tt[int(np.argmax(d)) + 3] + REL_BIAS, a + 0.015), b - 0.003))
    _REL[(name, idx)] = out
    return out


def timeline_from(seg, rel=None):
    """the man's phones and times -> score.timeline's (notes, vowel targets, consonant events, end). rel: {index: the
    singer's own release time of that stop (label clock)} (HB_RELTOK, releases()); a stop without one keeps REL_FRAC"""
    import score as SC, articulate as AR
    off = LEAD - seg[0][0]
    vt, ev = [], []
    for k_, (a, b, p) in enumerate(seg):
        a += off; b += off; P = p.upper()
        if P in SC.VOWEL:
            vt.append((a, SC.VOWEL[P]))
        elif P in SC.DIPH:
            v1, v2 = SC.DIPH[P]; vt += [(a, v1), (a + 0.7 * (b - a), v2)]
        elif P == 'ER':
            vt.append((a, 'ah')); ev.append(('liquid', 'R', a + 0.3 * (b - a), b))
        elif P in AR.AFFRIC:                    # stop half, fricative half (as score.timeline expands them)
            s, f = AR.AFFRIC[P]; m = 0.5 * (a + b)
            ev.append(('stop', s, a, m)); ev.append((SC.kind(f)[0], f, m, b))
        elif RELFRAC and P in REL_FRAC:
            ev.append(('stop', P, a, (rel[k_] + off) if rel and k_ in rel else a + REL_FRAC[P] * (b - a)))
        else:
            ev.append((SC.kind(P)[0], P, a, b))
    if not vt:
        raise ValueError('phrase without a vowel')
    vt.sort(); ev.sort(key=lambda e: e[2])
    # d39 (SPEAKER_VINPHASE): the man's labels carry no syllables; a vowel's onset = the consonants since the previous vowel
    # target (maximal onset: a single intervocalic consonant is the onset), its first one when they are all onset-legal
    # here taken as the last one (conservative for clusters: a coda before it is not moved)
    SC._VON.clear()
    for j in range(1, len(vt)):
        cs = [e for e in ev if vt[j - 1][0] < e[2] < vt[j][0] and e[3] <= vt[j][0] + 1e-9]
        if cs: SC._VON[j] = (cs[-1][2], cs[-1][1])
    end = seg[-1][1] + off + AR.TAIL
    return [(50, end, vt[0][1])], vt, ev, end


def pitch_track(x, sr, t0, t1, cps=100, lo=70, hi=400):
    """Praat pitch of the man's phrase at the control rate; unvoiced gaps filled by interpolation (the score's pitch target)"""
    import parselmouth
    snd = parselmouth.Sound(x[int(t0 * sr):int(t1 * sr)].astype(float), sr)
    p = snd.to_pitch(time_step=1.0 / cps, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f = p.selected_array['frequency']
    v = f > 0
    if v.sum() < 3:
        raise ValueError('no pitch')
    tq = np.arange(0, t1 - t0, 1.0 / cps)
    return np.interp(tq, tt[v], f[v])


def read_wav(path):
    from scipy.io import wavfile
    sr, x = wavfile.read(path); x = x.astype(float)
    if x.ndim > 1: x = x.mean(1)
    return sr, x / (np.abs(x).max() + 1e-12)


def render(name, idx, tag='r41'):
    import score as SC, v2
    t0, t1, seg = phrases(name)[idx]
    cps = v2.CPS
    sr, x = read_wav(os.path.join(NUS_WAV, name + '.wav'))
    f_man = pitch_track(x, sr, t0, t1, cps, hi=f0_hi(name))
    i0 = int(LEAD * cps)
    real = SC.timeline
    rel = releases(name, idx) if RELTOK else None
    SC.timeline = lambda sylls, P0=5.7: timeline_from(seg, rel)
    try:   # 3b-3: the man's pitch on the build's clock (frame i0 + j = his frame j), for the vowel opening (SPEAKER_OPEN_K)
        art = SC.build([], cps, pitch=((i0 + np.arange(len(f_man))) / cps, f_man))
    finally:
        SC.timeline = real
    nf = len(art['lens'])
    f0 = np.full(nf, f_man[0])
    n = min(len(f_man), nf - i0); f0[i0:i0 + n] = f_man[:n]; f0[i0 + n:] = f_man[n - 1]
    areas = np.asarray(art['aopen'], float)
    N = int(nf / cps * v2.FS)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    # 3b-1: the breath follows the man's notes (score.breath) when SPEAKER_BREATH_P is set; else the constant HB_P0
    # a1: the breath's rise placed on the first sound that needs the voice (SPEAKER_ONSET=1; a phrase-initial h is the rise itself)
    tv = LEAD + ((seg[1][0] - seg[0][0]) if seg[0][2] == 'hh' and len(seg) > 1 else 0.0)
    # a2: SPEAKER_ONSET=2 lets the ear's first pass move the rise (score.ear's rise=); the breath is rebuilt with that start
    Pl = dict(p=SC.breath(f0, cps, N, t_voice=tv) if SC.BREATH_P > 0 else v2.lung(N, P0))
    def set_start(sh):
        Pl['p'] = SC.breath(f0, cps, N, start=sh) if SC.BREATH_P > 0 else v2.lung(N, P0, start=sh)
    go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f,
                            Pl['p'], teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    f0c = SC.pitch_command(f0, areas, art['lens'], cps)       # 3b-2: through the body's map when SPEAKER_PITCHMAP=1
    fn = 'hb_%s_p%02d_%s' % (name, idx, tag)
    try:
        keep = SC.RISE_EVERY and seg[0][2].lower() not in SC.RISE_FIRST      # a3: those keep the rise as built
        y, ug, ag = _render(go, f0c, f0, nf, i0, n, cps, name, rise=None if keep else (tv, set_start))
        nonfinite = None
    except v2.NonFinite as e:
        # plan revision 7 (d): a non-finite render is a loud failure. The phrase is written as silence so the bench's
        # tables keep their rows (as b3's "silent"), and its JSON says so; bench.py counts, prints and marks the row.
        print('NON-FINITE %s at %.3f s' % (fn, e.t), file=sys.stderr, flush=True)
        y = np.zeros(int(len(art['lens']) / cps * 44100)); nonfinite = float(e.t)
    ya = np.asarray(y, float)
    health = dict(nonfinite_at=nonfinite, crest=float(np.abs(ya).max() / (np.sqrt(np.mean(ya ** 2)) + 1e-30)) if nonfinite is None else None)
    v2.save(y, fn)
    # the man's own phrase, cut the same way (LEAD before the first phone), for listening side by side
    a = int(max(0.0, t0 - LEAD) * sr); b = int((t1 + 0.25) * sr)
    v2.save(np.concatenate([np.zeros(int(max(0.0, LEAD - t0) * sr)), x[a:b]]), 'hb_%s_p%02d_man' % (name, idx))
    json.dump(dict(name=name, idx=idx, t0=t0, t1=t1, off=LEAD - t0, seg=seg, rel=({str(k): v for k, v in rel.items()} if rel else None), f0_man=[float(v) for v in f_man],
                   opening=art.get('opening', []), health=health, rise=getattr(SC.ear, 'last_rise', None)),
              open(os.path.join(REN, fn + '.json'), 'w'))
    return fn


def _render(go, f0c, f0, nf, i0, n, cps, name, rise=None):
    import score as SC
    y, ug, ag = go(f0c)
    # v2 has no pitch reflex yet: its command -> pitch map is calibrated at one note (V2_F0Q1). A singer corrects by ear; here
    # one open-loop pass does it: the command is scaled by (his pitch / ours) per frame where both are voiced, smoothed 50 ms.
    # Declared, so that the comparison is about the sound and not a semitone of detuning.
    if PITCH_FIX:
        # P3 (2026-11-11): each pass multiplies the command by (his / ours), clipped to 0.8-1.25 per pass. Revision 5: the
        # pass is the singer's ear in score (SC.ear); its passes are SPEAKER_EAR_N when set (> 0), else HB_PITCHFIX_N
        # (default 1 = as before). The ear listens where the man sings (his track's frames).
        npass = SC.EAR_N if SC.EAR_N > 0 else int(os.environ.get('HB_PITCHFIX_N', '1'))
        fr = np.arange(nf)
        (y, ug, ag), _ = SC.ear(go, f0c, f0, (fr >= i0) & (fr < i0 + n), cps, f0_hi(name), n=npass, out=(y, ug, ag), rise=rise)
    # b3 (2026-11-12) / revision 7: each render records its state: first non-finite time (s, None if finite; v2 now
    # raises) and the crest (peak / rms: a finite blow-up squashes the phrase under the pitch tracker's threshold)
    return y, ug, ag


def ensure_files(fn, J):
    """the two wavs a comparison reads, rebuilt when only the stored mp3 / the NUS file is there (wavs are not in git):
    ours decoded from its mp3, the man's phrase cut again from his file exactly as render() cut it"""
    import subprocess
    w = os.path.join(REN, fn + '.wav')
    if not os.path.exists(w) and os.path.exists(w[:-4] + '.mp3'):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w[:-4] + '.mp3', '-ar', '44100', '-ac', '1', w], check=True)
    m = os.path.join(REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx']))
    if not os.path.exists(m):
        import v2
        sr, x = read_wav(os.path.join(NUS_WAV, J['name'] + '.wav'))
        a = int(max(0.0, J['t0'] - LEAD) * sr); b = int((J['t1'] + 0.25) * sr)
        v2.save(np.concatenate([np.zeros(int(max(0.0, LEAD - J['t0']) * sr)), x[a:b]]), 'hb_%s_p%02d_man' % (J['name'], J['idx']))


# ---------------------------------------------------------------- comparison
HOP = 0.005; NB = 40; FLO, FHI = 100.0, 8000.0; NSEG = 8; FLOOR_DB = -60.0
VOWELS = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}


def melspec(x, sr):
    """log-mel spectrogram (dB), 40 bands 0.1-8 kHz, 23 ms window, 5 ms hop -> (frames, NB), frame times"""
    from scipy.signal import stft
    nper = int(0.023 * sr); hop = int(HOP * sr)
    f, t, Z = stft(x, sr, nperseg=nper, noverlap=nper - hop, boundary=None, padded=False)
    P = np.abs(Z) ** 2
    mel = lambda h: 2595 * np.log10(1 + h / 700.0)
    edges = 700 * (10 ** (np.linspace(mel(FLO), mel(FHI), NB + 2) / 2595) - 1)
    W = np.zeros((NB, len(f)))
    for i in range(NB):
        lo, c, hi = edges[i:i + 3]
        W[i] = np.clip(np.minimum((f - lo) / (c - lo), (hi - f) / (hi - c)), 0, None)
    M = 10 * np.log10(W @ P + 1e-12)
    return M.T, t


def norm_level(M, t, seg):
    """dB re the median total level of the file's vowels; floor at FLOOR_DB (so silence vs silence is not noise)"""
    tot = 10 * np.log10(np.sum(10 ** (M / 10), 1))
    vs = np.concatenate([tot[(t >= a) & (t < b)] for a, b, p in seg if p in VOWELS] or [tot])
    return np.maximum(M - np.median(vs), FLOOR_DB)


def phone_frames(M, t, a, b, n=NSEG):
    """the phone's frames resampled to n points across its interval (shape n x NB)"""
    q = a + (np.arange(n) + 0.5) / n * (b - a)
    return np.stack([np.interp(q, t, M[:, j]) for j in range(M.shape[1])], 1)


ROOM = os.environ.get('HB_ROOM', '0') == '1'       # stage 1: add the recordings' measured 100-300 Hz tail to OUR side (room.py)


def load_spec(path, seg, ours=False):
    sr, x = read_wav(path)
    if ours and ROOM:
        import room
        x = room.tail(x, sr); x = x / (np.abs(x).max() + 1e-12)
    M, t = melspec(x, sr)
    return norm_level(M, t, seg), t


def phrase_seg_in_file(json_or_name, idx=None):
    """phone list with times in the cut file's clock (the cut starts LEAD before the first phone)"""
    J = json.load(open(json_or_name)) if idx is None else None
    seg = J['seg']; off = J['off']
    return [(a + off, b + off, p) for a, b, p in seg]


def align(sa, sb):
    """phone-label alignment of two singers' versions of a phrase -> index pairs with the same label"""
    import difflib
    la = [p for _, _, p in sa]; lb = [p for _, _, p in sb]
    out = []
    for blk in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_matching_blocks():
        out += [(blk.a + k, blk.b + k) for k in range(blk.size)]
    return out


def dist_pairs(MA, tA, sA, MB, tB, sB, pairs):
    """per matched phone: mean |dB| over bands and NSEG points"""
    return [(sA[i][2], float(np.mean(np.abs(phone_frames(MA, tA, *sA[i][:2]) - phone_frames(MB, tB, *sB[j][:2])))))
            for i, j in pairs]


def other_man(name):
    singer, _, song = name.split('_')
    a, b = (PAIRS_W if singer in WOMEN else PAIRS)[song]
    return '%s_sing_%s' % (b if singer == a else a, song)


def match_phrase(seg, name2):
    """the other man's phrase with the most labels in common (same lyrics line)"""
    best = None
    for k, (t0, t1, s2) in enumerate(phrases(name2)):
        n = len(align(seg, s2))
        if best is None or n > best[0]:
            best = (n, k, t0, t1, s2)
    return best


def compare(fn):
    """ours vs man1 (same timing), man2 vs man1 (aligned by label), ours vs man2: per phone, on the phones all three share"""
    J = json.load(open(os.path.join(REN, fn + '.json')))
    name, idx = J['name'], J['idx']
    s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    ensure_files(fn, J)
    M1, t1 = load_spec(os.path.join(REN, 'hb_%s_p%02d_man.wav' % (name, idx)), s1)
    MO, tO = load_spec(os.path.join(REN, fn + '.wav'), s1, ours=True)
    name2 = other_man(name)
    n, k2, a2, b2, seg2 = match_phrase(J['seg'], name2)
    sr, x2 = read_wav(os.path.join(NUS_WAV, name2 + '.wav'))
    s2 = [(a - a2 + LEAD, b - a2 + LEAD, p) for a, b, p in seg2]
    c = int(max(0.0, a2 - LEAD) * sr)
    x2c = np.concatenate([np.zeros(int(max(0.0, LEAD - a2) * sr)), x2[c:int((b2 + 0.25) * sr)]])
    M2, t2 = melspec(x2c, sr); M2 = norm_level(M2, t2, s2)
    pairs = align(s1, s2)
    srm, xm = read_wav(os.path.join(REN, 'hb_%s_p%02d_man.wav' % (name, idx))); sro, xo = read_wav(os.path.join(REN, fn + '.wav'))
    ear = {'m1': {}, 'o': {}, 'm2': {}}
    if EAR:                               # the phone recognizer (needs torch + transformers; HB_EAR=0 or a missing package: distances only)
        try:
            import phone_ear as PE
            for k_, (xx, ss_, rr) in dict(m1=(xm, s1, srm), o=(xo, s1, sro), m2=(x2c, s2, sr)).items():
                P, tp = PE.posteriors(xx, rr)
                ear[k_] = {(round(w['a'], 4)): w for w in PE.score(P, tp, ss_)}
        except ImportError:
            pass
    rows = []
    for i, j in pairs:
        n = max(NSEG, int(round((s1[i][1] - s1[i][0]) / HOP)))       # one point per 5 ms of the man's phone
        f1 = phone_frames(M1, t1, *s1[i][:2], n); fo = phone_frames(MO, tO, *s1[i][:2], n); f2 = phone_frames(M2, t2, *s2[j][:2], n)
        d = lambda u, v: np.mean(np.abs(u - v), 1)                     # per point, mean over bands
        rows.append(dict(ph=s1[i][2], t=round(s1[i][0], 3), dur=round(s1[i][1] - s1[i][0], 3),
                         ours_man1=float(d(fo, f1).mean()), man2_man1=float(d(f2, f1).mean()), ours_man2=float(d(fo, f2).mean()),
                         pk_ours_man1=float(d(fo, f1).max()), pk_man2_man1=float(d(f2, f1).max()), pk_ours_man2=float(d(fo, f2).max())))
        for k_, ss_, q in (('m1', s1, i), ('o', s1, i), ('m2', s2, j)):
            w = ear[k_].get(round(ss_[q][0], 4))
            rows[-1]['heard_' + k_] = None if w is None else w['top']
            rows[-1]['right_' + k_] = None if w is None else bool(w['right'])
    return dict(fn=fn, man1=name, man2=name2, phrase2=k2, text=' '.join(p for _, _, p in s1), rows=rows)


def degrade_check(name, idx):
    """the yardstick must see damage: the man's own phrase with (a) a 1 ms click at every consonant boundary, (b) a 2 kHz
    low-pass (muffled); distance to the clean file at the touched phones vs the untouched ones"""
    from scipy.signal import butter, sosfiltfilt
    J = json.load(open(os.path.join(REN, 'hb_%s_p%02d_r41.json' % (name, idx))))
    s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    sr, x = read_wav(os.path.join(REN, 'hb_%s_p%02d_man.wav' % (name, idx)))
    M0, t0 = melspec(x, sr); M0 = norm_level(M0, t0, s1)
    xc = x.copy(); rng = np.random.default_rng(0); hit = set()
    for i, (a, b, p) in enumerate(s1):
        if p not in VOWELS:
            k = int(a * sr); xc[k:k + int(0.001 * sr)] += 0.5 * rng.standard_normal(int(0.001 * sr)); hit.add(i)
    xm = sosfiltfilt(butter(4, 2000, fs=sr, output='sos'), x)
    out = {}
    for tag, y in (('click', xc), ('muffle', xm)):
        M, t = melspec(y, sr); M = norm_level(M, t, s1)
        nn = lambda a, b: max(NSEG, int(round((b - a) / HOP)))
        d = [float(np.mean(np.abs(phone_frames(M, t, a, b, nn(a, b)) - phone_frames(M0, t0, a, b, nn(a, b))), 1).max()) for a, b, p in s1]
        out[tag] = dict(touched=float(np.median([d[i] for i in hit])) if tag == 'click' else float(np.median(d)),
                        untouched=float(np.median([d[i] for i in range(len(d)) if i not in hit])) if tag == 'click' else None)
    return out


CLASS = {**{v: 'vowel' for v in VOWELS}, **{p: 'stop' for p in ('p', 't', 'k', 'b', 'd', 'g', 'ch', 'jh')},
         **{p: 'fricative' for p in ('f', 'th', 's', 'sh', 'v', 'dh', 'z', 'zh', 'hh')},
         **{p: 'nasal' for p in ('m', 'n', 'ng')}, **{p: 'liquid/glide' for p in ('l', 'r', 'w', 'y')}}


def report(path=None):
    """the distance map: per class and per phone, ours vs the two men against man vs man; the recognizer on all three"""
    R = json.load(open(path or os.path.join(REN, 'hb_%s_table.json' % TAG)))
    def line(rows, lab):
        g = lambda k: np.median([w[k] for w in rows])
        rt = lambda k: np.mean([w[k] for w in rows if w.get(k) is not None]) * 100
        return '%-13s %4d  %5.1f %5.1f %+5.1f | peak %5.1f %5.1f | heard right: man %3.0f%%  other man %3.0f%%  ours %3.0f%%' % (
            lab, len(rows), g('ours_man1'), g('man2_man1'), g('ours_man1') - g('man2_man1'), g('pk_ours_man1'), g('pk_man2_man1'),
            rt('right_m1'), rt('right_m2'), rt('right_o'))
    out = ['phrases %d, phones %d (matched in both men)' % (len({w['fn'] for w in R}), len(R)),
           '%-13s %4s  %5s %5s %5s | %10s %5s |' % ('', 'n', 'ours', 'man', 'gap', 'ours', 'man'), line(R, 'ALL')]
    for c in ('vowel', 'stop', 'fricative', 'nasal', 'liquid/glide'):
        rows = [w for w in R if CLASS.get(w['ph']) == c]
        if rows: out.append(line(rows, c))
    out.append('-- per phone (n >= 6), largest gap first')
    ph = {}
    for w in R: ph.setdefault(w['ph'], []).append(w)
    for p, rows in sorted(ph.items(), key=lambda kv: -(np.median([w['ours_man1'] for w in kv[1]]) - np.median([w['man2_man1'] for w in kv[1]]))):
        if len(rows) >= 6: out.append(line(rows, p))
    conf = {}
    for w in R:
        if w.get('right_o') is False and w.get('right_m1'): conf.setdefault(w['ph'], []).append(w['heard_o'])
    out.append('-- what the recognizer hears in ours where it heard the man right (most common)')
    from collections import Counter
    for p, hs in sorted(conf.items(), key=lambda kv: -len(kv[1]))[:14]:
        out.append('  %-3s -> %s' % (p, ', '.join('%s %d' % kv for kv in Counter(hs).most_common(4))))
    return '\n'.join(out)


if __name__ == '__main__':
    if sys.argv[1] == 'render':
        print(render(sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else 'r41'))
    elif sys.argv[1] == 'batch':          # batch <n phrases per file> <file> [file ...]
        import time
        for name in sys.argv[3:]:
            for i in range(min(int(sys.argv[2]), len(phrases(name)))):
                t0 = time.time()
                try:
                    print(render(name, i, TAG), '%.0f s' % (time.time() - t0), flush=True)
                except Exception as e:
                    print('skip', name, i, repr(e)[:120], flush=True)
    elif sys.argv[1] == 'compare':
        r = compare(sys.argv[2])
        print(r['man1'], 'vs', r['man2'], 'phrase', r['phrase2'], ':', r['text'])
        print('%-4s %6s %9s %9s %9s   peak: %7s %7s %7s' % ('ph', 't', 'ours-m1', 'm2-m1', 'ours-m2', 'o-m1', 'm2-m1', 'o-m2'))
        for w in r['rows']:
            print('%-4s %6.2f %9.1f %9.1f %9.1f         %7.1f %7.1f %7.1f' % (w['ph'], w['t'], w['ours_man1'], w['man2_man1'], w['ours_man2'],
                  w['pk_ours_man1'], w['pk_man2_man1'], w['pk_ours_man2']))
        for k in ('ours_man1', 'man2_man1', 'ours_man2', 'pk_ours_man1', 'pk_man2_man1', 'pk_ours_man2'):
            print(k, 'median %.1f dB' % np.median([w[k] for w in r['rows']]))
    elif sys.argv[1] == 'table':
        import glob
        allr = []
        for j in sorted(glob.glob(os.path.join(REN, 'hb_*_%s.json' % TAG))):
            fn = os.path.basename(j)[:-5]
            try:
                r = compare(fn)
            except Exception as e:
                print('skip', fn, repr(e)[:100]); continue
            for w in r['rows']: w['fn'] = fn
            allr += r['rows']; print(fn, len(r['rows']), flush=True)
        json.dump(allr, open(os.path.join(REN, 'hb_%s_table.json' % TAG), 'w'))
    elif sys.argv[1] == 'report':
        print(report())
    elif sys.argv[1] == 'degrade':
        print(degrade_check(sys.argv[2], int(sys.argv[3])))


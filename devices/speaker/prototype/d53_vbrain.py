"""d53: the first trained part of the brain: the velum. It replaces the plan's velum rules (D3 seal, VEL_SHUT, NVN,
VPOBS) with one learned timing per join class: for a nasal's opening (class of what is before it) and its closing (class
of what follows), the time the port is half-open re the nasal's label edge (dt, s) and the movement's 10-90 % time
(tau, s; min-jerk). The port's size is the body's (the nasal's a_np x PORT_K, unchanged). Movement times 60-250 ms
10-90 % and offsets within +-150 ms (hand-picked bounds, flagged: no measured velum speed here yet).
v1 (trained on the two level paths only) gamed them: the port stayed open 65-70 ms into the next consonant, nasal hum
filled the singers' low band there and the consonant lost its pressure (held-out 22 lines: Whisper 0.699 -> 0.526).
v2 adds the listener: the phone recognizer's CTC loss of the snippet's own phones (nats per phone); a setting may not
make it worse than the plan's rules by more than LISTEN_TOL (penalty LISTEN_W dB per nat beyond). Trained on short sung snippets against the singers' paths (d53_vtarget: 60-500 Hz and 1-4 kHz levels re
the nasal's middle, aligned on its edges; GTSinger + NUS men sung), one class at a time (each class moves only its own
joins), then checked jointly.
    python3 d53_vbrain.py fit [classes]      -> research/runs/d53/vbrain.json (theta, losses)
    python3 d53_vbrain.py eval [theta.json]  -> per-class loss, rule plan vs brain"""
import os, sys, json, time, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd53'); os.makedirs(OUT, exist_ok=True)
import d53_vtarget as VT

ON = ('V', 'vfric', 'vstop_h', 'vstop', 'vl', 'son'); OFF = ('V', 'vobs', 'dh', 'vl', 'son')
# snippets: (text, syllables) covering each class (both edges are measured in every snippet)
SNIP = {
    ('on', 'V'): ['a man', 'any', 'lemon', 'the moon', 'running'],
    ('on', 'vfric'): ['give me', 'his name', 'love me', 'with no', 'is near'],
    ('on', 'vstop_h'): ['cold night', 'good night', 'rob me', 'red nose'],
    ('on', 'vstop'): ['old man', 'big man', 'bad mood', 'web news'],
    ('on', 'vl'): ["it's me", 'stop now', 'eat more', 'kiss me', 'snow'],
    ('on', 'son'): ['all men', 'her name', 'will need', 'far more'],
    ('off', 'V'): ['any', 'lemon', 'many', 'moaning', 'the moon is'],
    ('off', 'vobs'): ['hands', 'find', 'number', 'kingdom', 'send it'],
    ('off', 'dh'): ['on the', 'in the', 'and the', 'when the'],
    ('off', 'vl'): ['dance', 'want it', 'pink', 'lamp', 'ninety'],
    ('off', 'son'): ['only', 'Henry', 'gently', 'sunrise'],
}
T_MIN, T_MAX, D_MAX = 0.06, 0.25, 0.15
LISTEN_TOL, LISTEN_W = 0.05, 10.0


def theta0():
    """start: today's plan in spirit (half-open 40 ms before the onset, shut 40 ms after the offset, 35 ms moves) -- the
    brain learns from here; it is not the rule set itself"""
    return {'on': {c: [-0.04, 0.06] for c in ON}, 'off': {c: [0.04, 0.06] for c in OFF}}


def _mj(t, t0, t1):
    import score as SC
    return SC.SV.minjerk((t - t0) / max(t1 - t0, 1e-9))


def classify(M):
    """the motor plan's nasals with their two join classes"""
    ev = sorted(M['ev'], key=lambda e: e[2]); vts = [t for t, _ in M['vt']]; out = []
    for j, (k, p, a, b) in enumerate(ev):
        if k != 'nasal': continue
        pv = [e for e in ev if abs(e[3] - a) < 0.03 and e is not ev[j] and e[2] < a]
        nx = [e for e in ev if abs(e[2] - b) < 0.03 and e is not ev[j] and e[2] > a]
        cp = VT.on_class(pv[-1][1].lower(), p.lower()) if pv else ('V' if any(v < a - 0.02 for v in vts) else None)
        cn = VT.off_class(nx[0][1].lower()) if nx else ('V' if b < M['final'] and any(v > b - 0.005 for v in vts) else None)
        out.append((p, a, b, cp, cn))
    return out


def velum(M, th):
    """the brain's velum: the motor plan with vp replaced. th['vlvl'] (optional): {'on': share, 'off': share} of the port
    kept partly open through the vowel before / after a nasal (the vowel's coarticulatory nasality, d51's shape)"""
    import score as SC
    SV = SC.SV
    tt = M['tt']; vp = np.zeros(len(tt)); lv = th.get('vlvl', {}); gs = []
    ends = sorted(e[3] for e in M['ev']); starts = sorted(e[2] for e in M['ev'])
    for p, a, b, cp, cn in classify(M):
        anp = SV.CONS[SC.PH[p]][7] * SC.PORT_K
        d_on, t_on = th['on'].get(cp or 'V')[:2]
        g_open = _mj(tt, a + d_on - 0.5 * t_on / 0.507, a + d_on + 0.5 * t_on / 0.507)
        if (cp or 'V') == 'V' and lv.get('on', 0) > 0:
            v0 = max([e for e in ends if e <= a - 0.02] + [0.0])
            pre = lv['on'] * _mj(tt, v0, v0 + 0.03) * (0.4 + 0.6 * _mj(tt, v0, a))
            g_open = np.maximum(g_open, np.where(tt <= a, pre, g_open))
        g = g_open
        if b < M['final'] - 1e-6:
            d_of, t_of = th['off'].get(cn or 'V')[:2]
            g_close = 1 - _mj(tt, b + d_of - 0.5 * t_of / 0.507, b + d_of + 0.5 * t_of / 0.507)
            if (cn or 'V') == 'V' and lv.get('off', 0) > 0:
                v1 = min([e for e in starts if e >= b + 0.02] + [b + 0.3])
                post = lv['off'] * (1 - 0.6 * _mj(tt, b, v1)) * (1 - _mj(tt, v1 - 0.03, v1))
                g_close = np.maximum(g_close, np.where(tt >= b, post, 0.0))
            g = np.minimum(g, g_close)
        vp = np.maximum(vp, anp * g); gs.append((a, b, anp * g))
    if th.get('nvn', 0):
        # the plan's D22 bridge (NVN): between two nasals with only vowels / sonorants between, the port stays open (the
        # brain v2 had no such rule: "moon and" opened and shut within the vowel)
        obs = [(e[2], e[3]) for e in M['ev'] if e[0] in ('stop', 'fric', 'h')]
        gs.sort()
        for (a1, b1, c1), (a2, b2, c2) in zip(gs[:-1], gs[1:]):
            if any(not (bo <= b1 - 0.005 or ao >= a2 + 0.005) for ao, bo in obs): continue
            m_ = (tt >= b1) & (tt <= a2); vp[m_] = np.maximum(vp[m_], min(float(c1.max()), float(c2.max())))
    M = dict(M); M['vp'] = vp
    return M


# the singers' vowel nasality next to a nasal (d51, A1-P0 re the same vowels between oral consonants, dB; NUS / GTSinger
# men mean) at 20 / 50 / 80 % of the vowel: before a nasal, after it
NAS_TGT = {'pre': (-1.95, -2.6, -3.2), 'post': (-2.1, -1.55, -1.2)}
LOWV = set('aa ae ah ao aw ay eh ey ow oy'.split())


def _nasality(y, sr, ph):
    """A1-P0 at 20 / 50 / 80 % of the non-high vowels next to a nasal -> {(side, frac): value}"""
    import parselmouth
    snd = parselmouth.Sound(y / (np.abs(y).max() + 1e-9), sr)
    P = snd.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400); F = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
    out = {}
    for i, (a, b, p) in enumerate(ph):
        if p not in LOWV or b - a < 0.08: continue
        sides = [s for s, j in (('pre', i + 1), ('post', i - 1)) if 0 <= j < len(ph) and ph[j][2] in VT.NAS]
        for s in sides:
            for fr in (0.2, 0.5, 0.8):
                t = a + fr * (b - a); v = a1p0(y, sr, t, P.get_value_at_time(t) or 0, F.get_value_at_time(1, t) or 0)
                if np.isfinite(v): out.setdefault((s, fr), []).append(v)
    return out


_ORAL = {}


def a1p0(x, sr, t, f0, F1):
    """A1-P0 (Chen 1997), as d51_nasality.a1p0 (copied: that file runs as a script on import)"""
    n = int(0.04 * sr); s = x[int(t * sr) - n // 2:int(t * sr) + n // 2]
    if len(s) < n or not (f0 > 60) or not (F1 > 400): return np.nan
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8 * n)); f = np.fft.rfftfreq(8 * n, 1 / sr)
    amp = lambda fc: 20 * np.log10(S[(f > fc - 0.3 * f0) & (f < fc + 0.3 * f0)].max() + 1e-12)
    hs = f0 * np.arange(1, int(4000 / f0) + 1)
    h1 = hs[np.argmin(np.abs(hs - F1))]
    p0c = [h for h in hs if 150 <= h <= 350 and abs(h - h1) > 0.5 * f0]
    if not p0c: return np.nan
    return amp(h1) - max(amp(h) for h in p0c)
def _render(args):
    text, th = args
    import voice, lyrics as LY, d44_corpus as C, v2
    nsyl = sum(len(LY.syllabify(LY.pron(t))) for t in LY._tokens(text))
    M = voice.plan(text, [(50, 0.347)] * nsyl)
    if th is not None: M = velum(M, th)
    y, sr, art = voice.sing_motor(M)
    ph = C.plan_phones(art['vowel_targets'], art['events'], len(art['lens']) / v2.CPS)
    y = np.nan_to_num(np.asarray(y, float))
    d = VT.joins([dict(id=text, phones=ph, load=lambda: (y, sr))])
    if th is not None and 'vlvl' in th:
        # the vowels' nasality re the same snippet sung with the velum shut (its own oral baseline, cached per worker)
        if text not in _ORAL:
            M0 = dict(M); M0['vp'] = np.zeros(len(M['tt'])); y0, sr0, art0 = voice.sing_motor(M0)
            _ORAL[text] = _nasality(np.nan_to_num(np.asarray(y0, float)), sr0, ph)
        nz = _nasality(y, sr, ph); rows = []
        for k, v in nz.items():
            if k in _ORAL[text]:
                rows.append(dict(id=text, nas='', side='nas', cls=k[0], t=k[1], lo=float(np.median(v) - np.median(_ORAL[text][k])), hi=np.nan))
        if rows: d = pd.concat([d, pd.DataFrame(rows)])
    return d, y.astype(np.float32), sr, [p for a_, b_, p in ph if p != 'sil']


_POOL = None
def measure(texts, th):
    global _POOL
    if _POOL is None:
        import multiprocessing as mp; _POOL = mp.get_context('fork').Pool(2)
    res = _POOL.map(_render, [(t, th) for t in texts])
    ds = [r[0] for r in res if len(r[0])]
    lst = [dict(id=t, nas='', side='lst', cls='all', t=0.0, lo=listen(r[1], r[2], r[3]), hi=np.nan) for t, r in zip(texts, res)]
    ds.append(pd.DataFrame(lst))
    return pd.concat(ds)


ARPA_IPA = {'aa': 'ɑː', 'ae': 'æ', 'ah': 'ʌ', 'ax': 'ə', 'ao': 'ɔː', 'aw': 'aʊ', 'ay': 'aɪ', 'eh': 'ɛ', 'er': 'ɚ', 'ey': 'eɪ',
            'ih': 'ɪ', 'iy': 'iː', 'ow': 'oʊ', 'oy': 'ɔɪ', 'uh': 'ʊ', 'uw': 'uː', 'b': 'b', 'ch': 'tʃ', 'd': 'd', 'dh': 'ð',
            'f': 'f', 'g': 'ɡ', 'hh': 'h', 'jh': 'dʒ', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n', 'ng': 'ŋ', 'p': 'p', 'r': 'ɹ',
            's': 's', 'sh': 'ʃ', 't': 't', 'th': 'θ', 'v': 'v', 'w': 'w', 'y': 'j', 'z': 'z', 'zh': 'ʒ'}
_LM = []
def listen(y, sr, phones):
    """the listener: CTC loss (nats per phone) of the snippet's own phones under the phone recognizer (d48's)"""
    import torch, d48_phones as D
    from math import gcd
    from scipy.signal import resample_poly
    if D._P is None: D.recog(np.zeros(16000, np.float32), 16000)
    voc = D._P.tokenizer.get_vocab()
    ids = [voc[ARPA_IPA[p]] for p in phones if ARPA_IPA.get(p) in voc]
    if not ids: return np.nan
    g = gcd(int(sr), 16000); x = resample_poly(np.asarray(y, float), 16000 // g, int(sr) // g)
    x = (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
    iv = D._P(x, sampling_rate=16000, return_tensors='pt').input_values
    with torch.no_grad():
        lp = torch.log_softmax(D._N(iv).logits[0], -1)
    l_ = torch.nn.functional.ctc_loss(lp[:, None, :], torch.tensor([ids]), torch.tensor([lp.shape[0]]), torch.tensor([len(ids)]),
                                      blank=D._P.tokenizer.pad_token_id, reduction='sum', zero_infinity=True)
    return float(l_) / len(ids)


_LREF = {}
def listen_ref(texts):
    key = tuple(texts)
    if key not in _LREF:
        d = measure(texts, None); _LREF[key] = float(d[d.side == 'lst'].lo.mean())
    return _LREF[key]


_TGT = None
def target():
    global _TGT
    if _TGT is None:
        d = pd.concat([pd.read_parquet(os.path.join(OUT, 'vtarget_%s.parquet' % s)) for s in ('nus', 'gt')])
        _TGT = VT.medians(d)
    return _TGT


def loss(d, side, cls, lref=None):
    """rms (dB) of ours' median path minus the singers' for one class, the low band and half-weighted mouth band"""
    o = d[(d.side == side) & (d.cls == cls)]
    if not len(o): return np.nan
    om = o.groupby('t')[['lo', 'hi']].median(); tg = target().loc[(side, cls)]
    j = om.index.intersection(tg.index)
    e = np.r_[(om.loc[j, 'lo'] - tg.loc[j, 'lo']).values, 0.5 * (om.loc[j, 'hi'] - tg.loc[j, 'hi']).values]
    l_ = float(np.sqrt(np.mean(e ** 2)))
    nz = d[(d.side == 'nas') & (d.cls == ('pre' if side == 'on' else 'post'))] if cls == 'V' else d.iloc[:0]
    if len(nz):
        # the vowel's nasality (A1-P0 effect) at 20 / 50 / 80 % vs the singers': a full port opened early is not a
        # partly nasal vowel, the band paths alone cannot tell them apart
        m = nz.groupby('t').lo.median(); tgt = NAS_TGT['pre' if side == 'on' else 'post']
        en = [m.get(fr, np.nan) - tv for fr, tv in zip((0.2, 0.5, 0.8), tgt)]
        en = [v for v in en if np.isfinite(v)]
        if en: l_ += float(np.sqrt(np.mean(np.square(en))))
    if lref is not None:
        lc = d[d.side == 'lst'].lo.mean()
        if np.isfinite(lc): l_ += LISTEN_W * max(0.0, float(lc) - lref - LISTEN_TOL)
    return l_


def fit_class(th, side, cls, log):
    """coordinate search on (dt, tau) for one class: a coarse grid, then a finer one around the best"""
    texts = SNIP[(side, cls)]
    def L(dt, tau):
        t2 = json.loads(json.dumps(th)); t2[side][cls] = [float(dt), float(tau)]
        return loss(measure(texts, t2), side, cls, listen_ref(texts))
    best = (L(*th[side][cls]), *th[side][cls]); log.append(dict(side=side, cls=cls, dt=best[1], tau=best[2], loss=best[0], stage='start'))
    for stage, dts, taus in (('coarse', np.linspace(-D_MAX, D_MAX, 7), (0.06, 0.12, 0.20)), ('fine', None, None)):
        if stage == 'fine':
            dts = best[1] + np.array([-0.03, -0.015, 0.0, 0.015, 0.03]); taus = np.clip(best[2] * np.array([0.7, 1.0, 1.4]), T_MIN, T_MAX)
        for dt in np.clip(dts, -D_MAX, D_MAX):
            for tau in taus:
                l_ = L(dt, tau); log.append(dict(side=side, cls=cls, dt=float(dt), tau=float(tau), loss=l_, stage=stage))
                if np.isfinite(l_) and l_ < best[0]: best = (l_, float(dt), float(tau))
        print('  %s %-8s %s best dt %+.3f tau %.3f loss %.2f dB' % (side, cls, stage, best[1], best[2], best[0]), flush=True)
    th[side][cls] = [best[1], best[2]]
    return th


def fit_vclass(th, side, log):
    """a vowel join: (dt, tau) and the partial port's share through the vowel, scored with the vowel's nasality too"""
    texts = SNIP[(side, 'V')]; th.setdefault('vlvl', {'on': 0.0, 'off': 0.0})
    def L(dt, tau, lv):
        t2 = json.loads(json.dumps(th)); t2[side]['V'] = [float(dt), float(tau)]; t2['vlvl'][side] = float(lv)
        return loss(measure(texts, t2), side, 'V', listen_ref(texts))
    best = None
    for lv in (0.0, 0.02, 0.04, 0.08, 0.15):
        for dt in (-0.10, -0.06, -0.03, 0.0, 0.03):
            for tau in (max(T_MIN, 0.06), 0.15):
                l_ = L(dt, tau, lv); log.append(dict(side=side, cls='V', dt=dt, tau=tau, lvl=lv, loss=l_, stage='v'))
                if np.isfinite(l_) and (best is None or l_ < best[0]): best = (l_, dt, tau, lv)
        print('  %s V lvl %.2f: best so far dt %+.3f tau %.3f lvl %.2f loss %.2f' % (side, lv, best[1], best[2], best[3], best[0]), flush=True)
    th[side]['V'] = [best[1], best[2]]; th['vlvl'][side] = best[3]
    return th


def evaluate(th):
    texts = sorted({t for v in SNIP.values() for t in v})
    d0 = measure(texts, None); d1 = measure(texts, th); rows = []
    for (side, cls) in SNIP:
        rows.append(dict(side=side, cls=cls, rules=loss(d0, side, cls), brain=loss(d1, side, cls)))
    rows.append(dict(side='listener', cls='nats/phone', rules=float(d0[d0.side == 'lst'].lo.mean()), brain=float(d1[d1.side == 'lst'].lo.mean())))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    os.environ['SPEAKER_EAR_N'] = '0'        # training: the velum does not need the pitch ear (set before score loads)
    cmd = sys.argv[1]
    fn = os.environ.get('VBRAIN_FILE', os.path.join(OUT, 'vbrain.json'))
    if cmd == 'fit':
        J = json.load(open(fn)) if os.path.exists(fn) else dict(theta=theta0(), log=[])
        th = J['theta']; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
        t0 = time.time()
        for (side, cls) in SNIP:
            if only and '%s:%s' % (side, cls) not in only and cls not in only: continue
            th = fit_class(th, side, cls, J['log'])
            J['theta'] = th; json.dump(J, open(fn, 'w'), indent=1)
        print('fit %.0f s' % (time.time() - t0))
    elif cmd == 'fitv':
        J = json.load(open(fn)); th = J['theta']; t0 = time.time()
        for side in ('on', 'off'):
            th = fit_vclass(th, side, J['log']); J['theta'] = th; json.dump(J, open(fn, 'w'), indent=1)
        print('fitv %.0f s' % (time.time() - t0))
    elif cmd == 'eval':
        th = json.load(open(sys.argv[2] if len(sys.argv) > 2 else fn))['theta']
        print(evaluate(th).round(2).to_string())

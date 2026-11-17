"""cx (2026-11-17): CHIMERA (jamesondh/chimera-vocal-synth, MIT) beside v2, measured with our own tools.

CHIMERA sings through `cxrun` (a 60-line Rust runner outside both repos, /home/claude/cx/cxrun: its own song planner,
segment durations and pitch given, writes the planned phone times). Everything is scored with human_bench / atlas
features, so both engines meet the men on the same yardstick.

    python3 cx_probe.py bands-check        # the band probe on the men (must give st3's men's numbers)
    python3 cx_probe.py atlas              # a-C-a / vowels in CHIMERA -> renders/atlas/cx_*.wav + scores
    python3 cx_probe.py bench              # the fast bench's 8 phrases in CHIMERA, men's durations and pitch
    python3 cx_probe.py report
"""
import os, sys, json, glob, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB

CX = os.environ.get('CX_BIN', '/home/claude/ref/chimera/target/release/cxrun')
OUT = os.path.join(HB.REN, 'cx'); os.makedirs(OUT, exist_ok=True)
RES = os.path.join(HERE, '..', 'research', 'runs', 'cx1'); os.makedirs(RES, exist_ok=True)

ARPA = dict(aa='ɑ', ae='æ', ah='ʌ', ao='ɔ', aw='aʊ', ay='aɪ', eh='ɛ', er='ɝ', ey='eɪ', ih='ɪ', iy='i', ow='oʊ', oy='ɔɪ',
            uh='ʊ', uw='u', b='b', ch='tʃ', d='d', dh='ð', f='f', g='g', hh='h', jh='dʒ', k='k', l='l', m='m', n='n',
            ng='ŋ', p='p', r='ɹ', s='s', sh='ʃ', t='t', th='θ', v='v', w='w', y='j', z='z', zh='ʒ')
IPA2 = {v: k for k, v in ARPA.items()}
IPA2.update({'ə': 'ah', 'ɚ': 'er'})
BANDS = ((1000, 4000), (4000, 8000), (8000, 12000), (12000, 20000))


# ------------------------------------------------------------------ rendering
def cx_render(seg, f0, fn, body='male'):
    """seg: [(a, b, arpa)] (s); f0: Hz per vowel (list, one per vowel in order) or one number.
    One sung note per vowel; consonants before a vowel are its onset (their durations given), consonants after the last
    vowel its coda. The note's beat is the vowel's start (bpm 60: beats = s). -> (wav, seg in the file's clock, arpa)"""
    vi = [i for i, (_, _, p) in enumerate(seg) if p in HB.VOWELS]
    if not vi:
        raise ValueError('no vowel')
    f0s = [f0] * len(vi) if np.isscalar(f0) else list(f0)
    syl, notes = [], []
    prev = 0
    for k, i in enumerate(vi):
        on = [dict(ipa=ARPA[p], dur=round(b - a, 4)) for a, b, p in seg[prev:i]]
        last = k == len(vi) - 1
        coda = [dict(ipa=ARPA[p], dur=round(b - a, 4)) for a, b, p in seg[i + 1:]] if last else []
        a, b, p = seg[i]
        syl.append(dict(text=p, onset=on, nucleus=dict(ipa=ARPA[p], stress=1), coda=coda, wordEnd=True, phraseEnd=last))
        nxt = seg[vi[k + 1]][0] if not last else b
        # the next onset consonants sound before the next beat: this note lasts to the next VOWEL's start
        midi = 69 + 12 * np.log2(f0s[k] / 440.0)
        notes.append([float(midi), float(nxt - a) if not last else float(b - a)])
        prev = i + 1
    t0 = HB.LEAD + seg[vi[0]][0] - seg[0][0]
    J = dict(bpm=60.0, t0=t0, vibrato=0.0, notes=notes, syllables=syl)
    jin = os.path.join(OUT, fn + '.in.json'); json.dump(J, open(jin, 'w'), ensure_ascii=False)
    wav = os.path.join(OUT, fn + '.wav'); js = os.path.join(OUT, fn + '.seg.json')
    subprocess.run([CX, jin, wav, js, body], check=True, capture_output=True)
    S = json.load(open(js))['segments']
    s = [(a, b, IPA2.get(ipa, ipa)) for a, b, ipa, kind in S]
    return wav, s


# ------------------------------------------------------------------ the band measure
def band_levels(x, sr, seg, idx):
    """dB re the file's vowels in BANDS, the phone's middle 60 % (Welch, 1024 points)"""
    from scipy.signal import welch
    def psd(a, b):
        y = x[int(a * sr):int(b * sr)]
        if len(y) < 1024: y = np.concatenate([y, np.zeros(1024 - len(y))])
        f, P = welch(y, sr, nperseg=1024)
        return f, P * len(y)            # energy-weighted so short and long pieces combine by duration
    vs = [psd(a, b) for a, b, p in seg if p in HB.VOWELS]
    fv = vs[0][0]; Pv = sum(P for _, P in vs) / sum((b - a) for a, b, p in seg if p in HB.VOWELS)
    ref = Pv[(fv >= 100) & (fv < 8000)].sum()
    a, b, p = seg[idx]; m = 0.2 * (b - a)
    f, P = psd(a + m, b - m); P = P / (b - a - 2 * m)
    out = [float(10 * np.log10(P[(f >= lo) & (f < hi)].sum() / ref + 1e-30)) for lo, hi in BANDS]
    sel = (f >= 1000) & (f < 10000)
    cen = float((f[sel] * P[sel]).sum() / P[sel].sum())
    return out, cen


def men_bands(phones=('s', 'sh', 'f', 'th', 'z', 'v')):
    """the six atlas men, every token of the phones, median per band (and centroid 1-10 kHz)"""
    import atlas as AT
    R = {p: [] for p in phones}
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        w = os.path.join(HB.NUS_WAV, name + '.wav')
        if not os.path.exists(w): continue
        seg = [(a, b, p) for a, b, p in HB.labels(name) if p not in ('sil', 'sp') and b - a >= 0.02]
        sr, x = HB.read_wav(w)
        for i, (a, b, p) in enumerate(seg):
            if p in R and b - a >= 0.05:
                # vowels of the phrase around it (+-2 s) as the reference
                loc = [(aa, bb, q) for aa, bb, q in seg if abs(aa - a) < 2.0]
                if not any(q in HB.VOWELS for _, _, q in loc): continue
                R[p].append(band_levels(x, sr, loc, loc.index((a, b, p))))
    return {p: dict(n=len(v), bands=np.median([b for b, c in v], 0).round(1).tolist(), cen=float(np.median([c for b, c in v])))
            for p, v in R.items() if v}


# ------------------------------------------------------------------ atlas in CHIMERA
def atlas():
    import atlas as AT
    refs = AT.load_refs(); res = {}
    for p, r in sorted(refs.items()):
        if r['n'] < 10 or p not in ARPA: continue
        try:
            if p in HB.VOWELS:
                seg = [(0.0, 0.5, p)]
                wav, s = cx_render(seg, AT.F0, 'cx_v_%s' % p)
                sr, x = HB.read_wav(wav)
                F = [F for q, F in AT.feats_of(x, sr, s)][0]
                res[p] = dict(iso=[AT.dist(F, r)], lvl=AT.level(F))
            else:
                ds, lv, bd = [], None, None
                for v in AT.CTX:
                    seg = AT.vcv(v, p, r['dur'])
                    wav, s = cx_render(seg, AT.F0, 'cx_%s_%s_%s' % (v, p, v))
                    sr, x = HB.read_wav(wav)
                    k = [i for i, q in enumerate(s) if q[2] == p]
                    if not k: raise ValueError('phone %s not in plan %s' % (p, s))
                    F = [F for q, F in AT.feats_of(x, sr, s)][k[0]]
                    ds.append(AT.dist(F, r))
                    if v == 'aa':
                        lv = AT.level(F); bd = band_levels(x, sr, s, k[0])
                res[p] = dict(iso=ds, lvl=lv, bands=bd[0], cen=bd[1], dur_cx=[b - a for a, b, q in s if q == p][0])
        except Exception as e:
            print('skip', p, repr(e)[:160], flush=True); continue
        print(p, np.round(res[p]['iso'], 1), 'men p90 %.1f' % r['p90'], flush=True)
    json.dump(res, open(os.path.join(RES, 'atlas_cx.json'), 'w'), indent=1)
    return res


def ours_bands(phones=('s', 'sh', 'f', 'th', 'z', 'v')):
    """band levels of OUR atlas a-C-a renders (renders/atlas/aa_<p>_aa<SFX>.wav, as atlas.ours wrote them)"""
    import atlas as AT
    refs = AT.load_refs(); out = {}
    for p in phones:
        fn = os.path.join(AT.OUT, 'aa_%s_aa%s.wav' % (p, AT.SFX))
        if not os.path.exists(fn): continue
        seg = AT.vcv('aa', p, refs[p]['dur']); off = HB.LEAD - seg[0][0]; s = [(a + off, b + off, q) for a, b, q in seg]
        sr, x = HB.read_wav(fn)
        b, c = band_levels(x, sr, s, 1); out[p] = dict(bands=b, cen=c)
    return out


# ------------------------------------------------------------------ the fast bench in CHIMERA
def bench():
    """each fast-bench phrase: CHIMERA sings the man's phones with his durations and his median pitch per vowel; per phone
    the same distance as human_bench.compare (ours_man1: CHIMERA vs the man; man2_man1 as the bench's)"""
    import bench as BE
    rows_all = []
    for name, idx in BE.FAST:
        t0, t1, seg = HB.phrases(name)[idx]
        seg = [(a - seg[0][0], b - seg[0][0], p) for a, b, p in seg]
        sr, xm = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
        a0 = t0
        f0 = []
        for a, b, p in seg:
            if p in HB.VOWELS:
                try:
                    tr = HB.pitch_track(xm, sr, a0 + a, a0 + b)
                    f0.append(float(np.median(tr)))
                except Exception:
                    f0.append(f0[-1] if f0 else 147.0)
        fn = 'cx_%s_p%02d' % (name, idx)
        wav, s = cx_render(seg, f0, fn)
        J = json.load(open(os.path.join(HB.REN, 'hb_%s_p%02d_s4c_m.json' % (name, idx)))) if os.path.exists(
            os.path.join(HB.REN, 'hb_%s_p%02d_s4c_m.json' % (name, idx))) else None
        # the man's cut (as the bench writes it) with his phones in its clock
        s1 = [(a + HB.LEAD, b + HB.LEAD, p) for a, b, p in seg]
        c = int(max(0.0, a0 - HB.LEAD) * sr)
        xmc = np.concatenate([np.zeros(int(max(0.0, HB.LEAD - a0) * sr)), xm[c:int((a0 + seg[-1][1] + 0.25) * sr)]])
        M1, tt1 = HB.melspec(xmc, sr); M1 = HB.norm_level(M1, tt1, s1)
        srx, xx = HB.read_wav(wav); MX, tX = HB.melspec(xx, srx); MX = HB.norm_level(MX, tX, s)
        pairs = HB.align(s1, s)
        for i, j in pairs:
            n = max(HB.NSEG, int(round((s1[i][1] - s1[i][0]) / HB.HOP)))
            f1 = HB.phone_frames(M1, tt1, *s1[i][:2], n); fx = HB.phone_frames(MX, tX, *s[j][:2], n)
            rows_all.append(dict(fn=fn, ph=s1[i][2], t=round(s1[i][0], 3), cx_man1=float(np.mean(np.abs(fx - f1))),
                                 dur_man=s1[i][1] - s1[i][0], dur_cx=s[j][1] - s[j][0]))
        print(fn, len(pairs), 'of', len(s1), 'phones matched', flush=True)
    json.dump(rows_all, open(os.path.join(RES, 'bench_cx.json'), 'w'), indent=1)
    return rows_all


# ------------------------------------------------------------------ the listening pair (typed text, each engine's own timing)
LISTEN = {
    'row': None,                                     # lines.LINES['row']
    'sells': None,
    'moon': None,
    'fish': ('Fresh fish she sells by the sea', [(50, 0.45), (52, 0.45), (50, 0.40), (48, 0.45), (50, 0.40), (52, 0.35),
                                                 (53, 1.10)]),
}


def listen():
    import lines as LN, lyrics as LY, score as SC, v2
    CLI = '/home/claude/ref/chimera/target/release/chimera'
    out = {}
    for key, tn in LISTEN.items():
        text, notes = tn if tn else LN.LINES[key]
        # ours: the product path (typed.render's steps, one note per syllable)
        sy = LY.parse(text, notes)
        art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS
        f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
        for m, d in art['notes']:
            f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
        N = int(nf / cps * v2.FS)
        hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
        areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N)
        go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                                teeth=art['teeth'], holds=hv)
        cmd = SC.pitch_command(f0, areas, art['lens'], cps)
        (y, ug, ag), _ = SC.ear(go, cmd, f0, tt < t, cps, 400.0)
        v2.save(y, 'cx/listen_%s_ours' % key)
        # CHIMERA: its CLI's melody file (its own planner, its default vibrato), the same words and notes (bpm 60: beats = s)
        jin = os.path.join(OUT, 'listen_%s.notes.json' % key)
        json.dump(dict(bpm=60.0, t0=0.4, lyrics=text.replace('-', ''), notes=[[float(m), float(d)] for m, d in notes]),
                  open(jin, 'w'))
        r = subprocess.run([CLI, 'render', 'notes', jin, os.path.join(OUT, 'listen_%s_chimera' % key), 'male'],
                           capture_output=True, text=True, cwd='/home/claude/ref/chimera')
        print(key, r.stdout.strip() or r.stderr.strip(), flush=True)
        out[key] = text
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'bands-check':
        print(json.dumps(men_bands(), indent=1))
    elif cmd == 'atlas':
        atlas()
    elif cmd == 'bench':
        bench()
    elif cmd == 'listen':
        listen()
    elif cmd == 'ours-bands':
        print(json.dumps(ours_bands(), indent=1))

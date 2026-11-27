"""D1 (2026-11-17): a typed line, phone by phone. Measurement only. The user's worst line: "Give me the moon and the cold
night" (lines.LINES['moon']): "the most unintelligible sentence ... like the formants swapping quite chaotically".

Ours: the product path (cx_probe.listen's steps), the plan's own phone times (score.timeline's consonant events, the
vowels in the gaps). CHIMERA: the same phones with the same durations and pitch (cx_probe.cx_render). Each phone is
scored like the atlas: its features (human_bench mel, time-normalised) against the six men's template for that phone,
the distance in dB and the men's p90 (atlas refs). Plus, per consonant, what the body did (ours only):
  noise     4-8 kHz level re the line's vowels (fricatives, stops)
  closure   the narrowest oral cell (cm^2) and the velum port (cm^2) at the phone's middle
  murmur    0.1-0.5 kHz level re the vowels (nasals)

    python3 line_probe.py moon
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB

VMAP = {'ih': 'ih', 'ii': 'iy', 'ah': 'ah', 'uu': 'uw', 'ow0': 'ow', 'ow1': 'ow', 'aa': 'ay', 'ee': 'eh', 'oo': 'uw',
        'er': 'er', 'ae': 'ae', 'eh': 'eh', 'ao': 'ao', 'aw': 'aw', 'ey': 'ey', 'oy': 'oy', 'uh': 'uh', 'iy': 'iy'}
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd1')


def plan_segments(text, notes):
    import lyrics as LY, score as SC
    sy = LY.parse(text, notes)
    _, vstarts, ev, end = SC.timeline(sy)
    cons = sorted([(a, b, p.lower()) for k, p, a, b in ev], key=lambda r: r[0])
    seg = []; t = 0.0
    first = min(a for a, b, p in cons + [(vstarts[0][0], 0, '')])
    t = min(first, vstarts[0][0])
    for a, b, p in cons + [(end, end, None)]:
        if a - t > 0.02:
            mid = 0.5 * (t + a)
            v = [vv for tv, vv in vstarts if tv <= mid + 1e-6]
            v = v[-1] if v else vstarts[0][1]
            name = VMAP.get(v, VMAP.get(v.rstrip('01'), v))
            if seg and seg[-1][2] == name and abs(seg[-1][1] - t) < 1e-6:
                seg[-1] = (seg[-1][0], a, name)
            else:
                seg.append((t, a, name))
        if p is not None:
            seg.append((a, b, p)); t = b
    return sy, seg


def render_ours(text, notes):
    """the typed-line render (cx_probe.listen's steps) keeping the plan for the body measures"""
    import lyrics as LY, score as SC, v2
    sy = LY.parse(text, notes)
    art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS
    f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
    for m, d in art['notes']:
        f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
    if SC.F0SHAPE2:                                    # d47: re-fitted on 4 300 sung changes, + fresh starts
        f0 = SC.note_f0_2(art['notes'], nf, cps, art.get('vowel_targets'))
    elif SC.F0SHAPE:                                   # d38: the change placed / shaped as sung
        f0 = SC.note_f0(art['notes'], art['events'], nf, cps, art.get('_sylls'))
    N = int(nf / cps * v2.FS)
    hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N, t_voice=art.get('t_voice'))   # d40: PREPHON
    v2.LAB_SPANS = [(a, b) for k_, ph, a, b, p in art['events'] if ph in ('f', 'v')]     # d37: V2_LABDENT
    go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                            teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    fv = SC.vibrato(f0, art['notes'], cps)      # d34: SPEAKER_VIB (off: f0 unchanged); the ear follows the sung target
    fv = SC.organic_pitch(fv, art['notes'], art['vowel_targets'], cps)   # d40: SPEAKER_ORGANIC (off: unchanged)
    cmd = SC.pitch_command(fv, areas, art['lens'], cps)
    (y, ug, ag), _ = SC.ear(go, cmd, fv, tt < t, cps, 400.0)
    if SC.INHALE > 0:
        y = np.r_[SC.inhale(art), np.asarray(y, float)]
    return y, getattr(v2, 'SR', 44100), art     # synth returns the output rate (44.1 kHz), not FS


def run(key):
    import lines as LN, atlas as AT, cx_probe as CX
    from scipy.signal import resample_poly, welch
    text, notes = LN.LINES[key]
    sy, seg = plan_segments(text, notes)
    refs = AT.load_refs()
    y, fs, art = render_ours(text, notes)
    x = np.asarray(y, float) if int(fs) == 44100 else resample_poly(y, 44100, int(fs)); sr = 44100
    # CHIMERA, the same phones and durations at the notes' pitch (one per vowel)
    f0v = [440.0 * 2 ** ((notes[min(i, len(notes) - 1)][0] - 69) / 12) for i in range(sum(1 for s in seg if s[2] in HB.VOWELS))]
    seg0 = [(a - seg[0][0], b - seg[0][0], p) for a, b, p in seg]
    wav, sc = CX.cx_render(seg0, f0v, 'line_%s' % key)
    src, xc = HB.read_wav(wav)
    res = []
    A = np.asarray(art['aopen'], float); cps = len(art['lens']) / (len(y) / fs)
    def band(xx, s_r, a, b, lo, hi):
        yy = xx[int(a * s_r):int(b * s_r)]
        if len(yy) < 256: yy = np.concatenate([yy, np.zeros(256 - len(yy))])
        f, P = welch(yy, s_r, nperseg=256)
        return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() * (len(yy)) + 1e-30)
    vref = lambda xx, s_r, S: 10 * np.log10(np.mean([10 ** (band(xx, s_r, a, b, 100, 8000) / 10) / max(b - a, 1e-3) for a, b, p in S if p in HB.VOWELS]))
    vo, vc = vref(x, sr, seg), vref(xc, src, sc)
    Fo = AT.feats_of(x, sr, seg); Fc = AT.feats_of(xc, src, sc)
    for i, (a, b, p) in enumerate(seg):
        if p not in refs: continue
        r = refs[p]
        row = dict(i=i, ph=p, t=round(a, 3), dur=round(b - a, 3), men_dur=round(r['dur'], 3) if p not in HB.VOWELS else None,
                   p90=round(r['p90'], 1), ours=round(AT.dist(Fo[i][1], r), 1))
        j = [k for k, s in enumerate(sc) if s[2] == p and abs((s[0]) - (a - seg[0][0]) - (sc[0][0])) < 0.15]
        if j: row['chimera'] = round(AT.dist(Fc[j[0]][1], r), 1)
        if p not in HB.VOWELS:
            def lv(xx, s_r, aa, bb, lo, hi, ref):
                return round(band(xx, s_r, aa, bb, lo, hi) - 10 * np.log10(max(bb - aa, 1e-3)) - ref, 1)
            row['noise_4_8'] = lv(x, sr, a, b, 4000, 8000, vo)
            row['murmur'] = lv(x, sr, a, b, 100, 500, vo)
            if j:
                ca, cb = sc[j[0]][:2]
                row['chim_noise_4_8'] = lv(xc, src, ca, cb, 4000, 8000, vc)
                row['chim_murmur'] = lv(xc, src, ca, cb, 100, 500, vc)
            fi = int(0.5 * (a + b) * cps)
            fi = min(fi, len(A) - 1)
            row['min_oral'] = round(float(A[fi, 4:].min()), 3)
            row['velum'] = round(float(np.asarray(art['vp'])[fi]), 3)
        res.append(row)
        print(json.dumps(row), flush=True)
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(text=text, seg=seg, rows=res), open(os.path.join(OUT, 'line_%s.json' % key), 'w'), indent=1)
    v2w = os.path.join(OUT, 'line_%s_ours.wav' % key)
    from scipy.io import wavfile
    wavfile.write(v2w, sr, (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'moon')

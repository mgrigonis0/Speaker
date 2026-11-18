"""D14 (2026-11-18): per-cycle pitch through a typed line, against its notes, with the pitch-correction ear on and off.
Every glottal cycle's F0 (v2's own flow, d9_cycles) in semitones re the note being sung; the plan's phones on top.
    [switches] python3 d14_line_f0.py row TAG"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lines as LN, lyrics as LY, score as SC, v2, d9_cycles as D, line_probe as LP


def glide(f0, notes, cps):
    """test of the diagnosis only (not the fix): each note change as a raised-cosine glide in semitones lasting the
    fastest human pitch change for its size (Xu & Sun 2002: rise 89.6 + 8.7 d ms, fall 100.0 + 5.8 d ms), centred
    on the note boundary"""
    st = 12 * np.log2(np.maximum(f0, 1) / 440.0); tt = np.arange(len(f0)) / cps; out = st.copy(); t = 0.0
    ms = [m for m, d in notes]; ds = [d for m, d in notes]
    for k in range(1, len(ms)):
        t += ds[k - 1]; dd = ms[k] - ms[k - 1]
        if dd == 0: continue
        T = (89.6 + 8.7 * abs(dd) if dd > 0 else 100.0 + 5.8 * abs(dd)) / 1000.0
        s = (tt > t - T / 2) & (tt < t + T / 2)
        out[s] = (ms[k - 1] - 69) + dd * 0.5 * (1 - np.cos(np.pi * (tt[s] - (t - T / 2)) / T))
    return 440.0 * 2 ** (out / 12)


def render(text, notes, ear=True):
    sy = LY.parse(text, notes); art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS
    f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
    for m, d in art['notes']:
        f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
    if os.environ.get('D14_GLIDE') == '1':
        f0 = glide(f0, art['notes'], cps)
    f0 = SC.vibrato(f0, art['notes'], cps)
    N = int(nf / cps * v2.FS)
    hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N)
    go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                            teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    cmd = SC.pitch_command(f0, areas, art['lens'], cps)
    if ear:
        (y, ug, ag), _ = SC.ear(go, cmd, f0, tt < t, cps, 400.0)
    else:
        y, ug, ag = go(cmd)
    return np.asarray(ug, float), f0, cmd, art, np.asarray(y, float)


if __name__ == '__main__':
    name, tag = sys.argv[1], sys.argv[2]
    text, notes = LN.LINES[name]
    sy, seg = LP.plan_segments(text, notes)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(18, 8), sharex=True); out = {}
    for i, ear in enumerate((True, False)):
        ug, f0, cmd, art, _y = render(text, notes, ear)
        t, f = D.cycles(ug); tgt = np.interp(t, np.arange(len(f0)) / v2.CPS, f0); st = 12 * np.log2(f / tgt)
        ok = np.abs(st) < 8
        d = np.abs(np.diff(st)); quick = int((d > 0.5).sum())
        ax[i].plot(t[ok], st[ok], '.-', ms=3, lw=0.6); ax[i].axhline(0, color='0.7'); ax[i].set_ylim(-4, 4)
        ax[i].plot(np.arange(len(cmd)) / v2.CPS, 12 * np.log2(np.maximum(cmd, 1) / np.maximum(f0, 1)), 'C3', lw=0.8, label='pitch command')
        for a, b, p in seg:
            ax[i].axvspan(a, b, color='0.93' if p in ('aa', 'ow', 'aw', 'eh', 'iy', 'ah', 'ay', 'uw', 'ao', 'ih', 'ey', 'er') else 'w', zorder=0)
            ax[i].text(0.5 * (a + b), 3.5, p, ha='center', fontsize=8)
        ax[i].set_title('%s, ear %s: per-cycle F0 re the note (st); cycle-to-cycle steps > 0.5 st: %d' % (name, 'on' if ear else 'off', quick))
        ax[i].legend(loc='lower right')
        out['ear_on' if ear else 'ear_off'] = dict(quick=quick, sd=float(np.std(st[ok])))
        # per phone: the largest cycle step inside each vowel
        rows = []
        for a, b, p in seg:
            s = (t > a) & (t < b) & ok
            if s.sum() > 3: rows.append((p, round(a, 2), round(float(np.abs(np.diff(st[s])).max()), 2), round(float(st[s].max() - st[s].min()), 2)))
        out['ear_on' if ear else 'ear_off']['phones'] = rows
        print('ear', ear, 'steps>0.5st', quick, '| per phone (phone, t, largest cycle step st, range st):', rows, flush=True)
    ax[-1].set_xlabel('s')
    dd = os.path.join(HERE, '..', 'research', 'runs', 'd14'); os.makedirs(dd, exist_ok=True)
    plt.tight_layout(); plt.savefig(os.path.join(dd, 'f0_%s_%s.png' % (name, tag)), dpi=70)
    json.dump(out, open(os.path.join(dd, 'f0_%s_%s.json' % (name, tag)), 'w'), indent=1)

"""C1 (plan revision 12, 2026-11-17): the cause of every click on the fast bench. Measurement only.

A click: archive/click_probe's broadband detector (2 ms frame, 6-20 kHz level > 12 dB over the +-25 ms median). At each
click the physics of the same render is read (v2.synth is wrapped to keep its inputs and traces; the last ear pass is the
saved sound) within +-6 ms:
  folds    the glottal flow's vibration (ug high-passed at 60 Hz, rms over 10 ms) changes by > 10 dB across the click
  closure  the narrowest oral cell crosses 2 x the contact area (0.02 cm^2) or moves by a factor > 3
  noise    the jet source switches: the narrowest cell crosses 0.5 / 0.3 cm^2 (v2's gate) or the jet's exit jumps a cell
  velum    the port moves by > 0.05 cm^2
  (none)   no event: the flow solve itself is the suspect
A click may carry several. Then the switch-off renders (bench tags) show which ones carry the count.

    python3 clk_probe.py trace [tag]          # renders the fast bench with traces -> research/runs/clk/trace_<tag>.json
    python3 clk_probe.py count tag [tag ...]  # click counts of bench renders hb_*_<tag>.wav (and the men's)
"""
import os, sys, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'archive'))
import human_bench as HB
RES = os.path.join(HERE, '..', 'research', 'runs', 'clk'); os.makedirs(RES, exist_ok=True)


def clicks_of(path_or_y, sr=44100, th=12.0):
    import click_probe as CP
    if isinstance(path_or_y, str):
        return CP.clicks(path_or_y, th)[0]
    from scipy.io import wavfile
    tmp = '/tmp/_clk.wav'; y = np.asarray(path_or_y, float)
    wavfile.write(tmp, sr, (y / (np.abs(y).max() + 1e-12) * 0.89 * 32767).astype(np.int16))
    return CP.clicks(tmp, th)[0]


def trace(tag='clk'):
    import v2, score as SC, bench as BE
    real = v2.synth; box = {}
    def wrap(areas, lens, vp, addu, f0_frames, Pl, cps=None, ncell=None, teeth=None, holds=None):
        y, ug, ag = real(areas, lens, vp, addu, f0_frames, Pl, cps=cps, ncell=ncell, teeth=teeth, holds=holds)
        box.update(areas=np.asarray(areas, float), vp=np.asarray(vp, float), teeth=np.asarray(teeth, float) if teeth is not None else None,
                   lens=np.asarray(lens, float), ug=ug, ag=ag, y=y, cps=cps or v2.CPS)
        return y, ug, ag
    v2.synth = wrap
    from scipy.signal import butter, sosfilt
    out = []
    for name, idx in BE.FAST:
        fn = HB.render(name, idx, tag)
        J = json.load(open(os.path.join(HB.REN, fn + '.json'))); s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        y = box['y']; ug = box['ug']; FS = v2.FS; cps = box['cps']
        A = np.maximum(box['areas'], v2.FLOOR); tf = np.arange(A.shape[0]) / cps
        amin_or = A[:, 1:].min(1)                         # narrowest oral / pharyngeal cell (glottis cell out)
        kmin = A[:, 4:].argmin(1) + 4
        vp = box['vp']
        hp = sosfilt(butter(2, 60, 'highpass', fs=FS, output='sos'), ug)
        w = int(0.010 * FS)
        def vib(t0, t1):
            a, b = int(t0 * FS), int(t1 * FS)
            return 10 * np.log10(np.mean(hp[max(a, 0):max(b, 1)] ** 2) + 1e-12)
        def at(arr, t):
            return np.interp(t, tf, arr)
        for t, lv in clicks_of(os.path.join(HB.REN, fn + '.wav')):
            ev = []
            if abs(vib(t - 0.012, t - 0.002) - vib(t + 0.002, t + 0.012)) > 10: ev.append('folds')
            win = np.linspace(t - 0.006, t + 0.006, 13)
            am = at(amin_or, win)
            if (am.min() < 0.02 < am.max()) or am.max() / max(am.min(), 1e-4) > 3: ev.append('closure')
            if any(am.min() < g < am.max() for g in (0.3, 0.5)) or len(set(np.round(np.interp(win, tf, kmin)).astype(int))) > 1 and am.min() < 0.5:
                ev.append('noise')
            vv = at(vp, win)
            if vv.max() - vv.min() > 0.05: ev.append('velum')
            ph = [p for a, b, p in s1 if a - 0.01 <= t < b + 0.01]
            pos = ''
            for a, b, p in s1:
                if a <= t < b:
                    pos = p + (':start' if t - a < 0.02 else (':end' if b - t < 0.02 else ':mid'))
            out.append(dict(fn=fn, t=round(t, 4), lv=round(lv, 1), ev=ev or ['none'], at=pos,
                            vib_before=round(vib(t - 0.012, t - 0.002), 1), vib_after=round(vib(t + 0.002, t + 0.012), 1),
                            amin=round(float(at(amin_or, t)), 4)))
        print(fn, sum(1 for r in out if r['fn'] == fn), 'clicks', flush=True)
    v2.synth = real
    json.dump(out, open(os.path.join(RES, 'trace_%s.json' % tag), 'w'), indent=1)
    summarize(out)
    return out


def summarize(out):
    from collections import Counter
    n = len(out)
    one = Counter('+'.join(sorted(r['ev'])) for r in out)
    anyc = Counter(e for r in out for e in r['ev'])
    print('clicks %d; named %d (%.0f %%)' % (n, sum(1 for r in out if r['ev'] != ['none']), 100.0 * sum(1 for r in out if r['ev'] != ['none']) / max(n, 1)))
    print('by combination:', dict(one.most_common()))
    print('any:', dict(anyc.most_common()))
    print('where:', dict(Counter(r['at'].split(':')[-1] if r['at'] else 'outside' for r in out)))


def count(tags):
    import bench as BE
    for tag in list(tags) + ['man']:
        n = 0; d = 0.0
        for name, idx in BE.FAST:
            f = os.path.join(HB.REN, 'hb_%s_p%02d_%s.wav' % (name, idx, tag))
            if not os.path.exists(f): continue
            c = clicks_of(f); n += len(c)
            from scipy.io import wavfile
            sr, x = wavfile.read(f); d += len(x) / sr
        print('%-14s %3d clicks in %.1f s  %.2f / s' % (tag, n, d, n / max(d, 1e-9)))


if __name__ == '__main__':
    if sys.argv[1] == 'trace':
        trace(sys.argv[2] if len(sys.argv) > 2 else 'clk')
    elif sys.argv[1] == 'count':
        count(sys.argv[2:])
    elif sys.argv[1] == 'sum':
        summarize(json.load(open(os.path.join(RES, 'trace_%s.json' % sys.argv[2]))))

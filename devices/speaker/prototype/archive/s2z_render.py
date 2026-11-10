"""S2z: the vowel phrase with the adopted singer config (adduction 0.45, gliding note changes), 5.7 and 10 cmH2O;
per-note cents, snap, onset rise (s3g_soft.report), >6 kHz click events; renders/s2z_<tag>_<mid|loud>.mp3.
Usage (from prototype/): python3 s2z_render.py <tag>"""
import sys, os, subprocess, json; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import butter, sosfilt
import singer as S, s3g_soft as Q
PHRASE = [(50, 1.0, 'aa'), (52, 1.0, 'ey'), (53, 1.0, 'ii'), (52, 1.0, 'oo'), (50, 1.6, 'uu')]


def events(y, fs=44100, thr=8.0):
    hp = sosfilt(butter(6, 6000, 'highpass', fs=fs, output='sos'), y); h = int(.002 * fs); k = len(y) // h
    e = np.sqrt(np.mean(hp[:k * h].reshape(k, h) ** 2, 1)); full = np.sqrt(np.mean(y[:k * h].reshape(k, h) ** 2, 1))
    v = full > 0.1 * np.median(full[full > 0.03 * full.max()]); m = np.median(e[v])
    return [(round(i * 0.002, 3), round(float(e[i] / m), 1)) for i in np.flatnonzero(v & (e > thr * m))]


if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'a'
    out = {}
    for P0, lab in ((5.7, 'mid'), (10.0, 'loud')):
        y, log = S.sing(PHRASE, P0=P0)
        r = Q.report(y, PHRASE, f'{tag} P0 {P0}')
        ev = events(y)
        out[lab] = dict(cents=[round(float(c), 1) for c in r['cents']], snap=round(float(r['snap']), 2),
                        snap_max=round(float(r['snap_max']), 2), rise_ms=round(float(r['rise_ms'])), events=ev,
                        pressures=[round(float(p), 2) for p in log['Pn']])
        print(lab, 'events', ev, flush=True)
        d = os.path.join(S.HERE, '..', 'renders'); name = f's2z_{tag}_{lab}'
        S.save(y, name + '.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, name + '.wav'), '-b:a', '160k',
                        os.path.join(d, name + '.mp3')], check=True)
        os.remove(os.path.join(d, name + '.wav'))
    json.dump(out, open(os.path.join(S.HERE, '..', 'renders', f's2z_{tag}.json'), 'w'), indent=1)

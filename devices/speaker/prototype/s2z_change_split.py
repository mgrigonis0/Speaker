"""S2z: which part of a note change makes the rough 'underlayer' (subharmonic / HNR dip on every vowel change in
the phrase). Two-note change /a/ D3 -> /e/ E3 at 5.7 cmH2O with one factor removed at a time:
  full        as in the phrase
  no_dip      breath does not dip between notes (DIP = 1)
  same_vowel  /a/ -> /a/ (pitch change only)
  same_pitch  D3 -> D3 (vowel change only)
Per variant: HNR and subharmonic level (energy at (k+1/2) F0 re k F0, k = 1..8) in a 0.2 s window centred on the
change vs the middle of the second note.
Usage (from prototype/): python3 s2z_change_split.py"""
import sys, json; sys.path.insert(0, '.')
import numpy as np, parselmouth
from parselmouth.praat import call
import singer as S
FS = 44100


def sub_db(y, t0, t1, f0):
    seg = y[int(t0 * FS):int(t1 * FS)]; X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / FS)
    h = sum(X[np.abs(fr - k * f0) < 0.1 * f0].sum() for k in range(1, 9))
    s = sum(X[np.abs(fr - (k + 0.5) * f0) < 0.1 * f0].sum() for k in range(1, 9))
    return float(10 * np.log10(s / h))


def measure(y):
    snd = parselmouth.Sound(y, FS); hn = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
    p = snd.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400); f = p.selected_array['frequency']; t = p.xs()
    def win(a, b):
        fm = f[(t >= a) & (t < b) & (f > 0)]; f0 = float(np.median(fm))
        return dict(hnr=round(call(hn, "Get mean", a, b), 1), sub=round(sub_db(y, a, b, f0), 1))
    return dict(change=win(0.9, 1.1), note2=win(1.3, 1.6))


VARS = {'full': ([(50, 1.0, 'aa'), (52, 1.0, 'ey')], {}), 'no_dip': ([(50, 1.0, 'aa'), (52, 1.0, 'ey')], dict(DIP=1.0)),
        'same_vowel': ([(50, 1.0, 'aa'), (52, 1.0, 'aa')], {}), 'same_pitch': ([(50, 1.0, 'aa'), (50, 1.0, 'ey')], {})}
if __name__ == '__main__':
    R = {}
    for name in (sys.argv[1:] or list(VARS)):
        ph, kw = VARS[name]; keep = {k: getattr(S, k) for k in kw}
        for k, v in kw.items(): setattr(S, k, v)
        try:
            y, log = S.sing(ph, P0=5.7)
        finally:
            for k, v in keep.items(): setattr(S, k, v)
        R[name] = measure(y); print(name, R[name], flush=True)
        S.save(y, f'../renders/_tmp_{name}.wav') if False else None
    json.dump(R, open('../renders/s2z_change_split.json', 'w'), indent=1)

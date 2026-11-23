"""d40: what is heard before the voice at a phrase's start? For each phrase start (after a pause >= 0.3 s): the first voiced
frame (Praat cc, a run of >= 3 x 10 ms), and in the 150 ms before it the level (broadband and 2-8 kHz) re the phrase's
first vowel's middle (broadband). By the first phone's class.
    python3 d40_onset.py nus            NUS-48E sung, men + women
    python3 d40_onset.py wav a.wav ...  our files that each hold one phrase from silence (first vowel = the loudest 100 ms)"""
import os, sys, glob, numpy as np
from scipy.signal import butter, sosfiltfilt
CLS = {**{p: 'vowel' for p in 'aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()},
       **{p: 'glide/liquid' for p in 'w y l r'.split()}, **{p: 'nasal' for p in 'm n ng'.split()},
       **{p: 'voiced stop' for p in 'b d g'.split()}, **{p: 'voiceless stop' for p in 'p t k'.split()},
       **{p: 'voiced fric' for p in 'v dh z zh jh'.split()}, **{p: 'voiceless fric' for p in 'f th s sh ch'.split()}, 'hh': 'h'}


def db(s): return 10 * np.log10(np.mean(s ** 2) + 1e-14) if len(s) > 8 else np.nan


def onset(x, sr, t_lab, t_end, vmid=None):
    """x: the file; t_lab: the first label's start; t_end: search the voice up to here; vmid: (a, b) of the first vowel"""
    import parselmouth
    i0 = max(int((t_lab - 0.4) * sr), 0); i1 = min(int((t_end + 0.05) * sr), len(x))
    seg = x[i0:i1]; p = parselmouth.Sound(seg, sr).to_pitch_cc(time_step=0.01, pitch_floor=70, pitch_ceiling=1100)
    f = p.selected_array['frequency']; ts = p.xs() + i0 / sr
    tv = None
    for k in range(len(f) - 2):
        if f[k] > 0 and f[k + 1] > 0 and f[k + 2] > 0 and ts[k] >= t_lab - 0.15: tv = ts[k]; break
    if tv is None: return None
    if vmid is None:
        w = int(0.1 * sr); L = [db(x[j:j + w]) for j in range(int(tv * sr), min(int((tv + 1.0) * sr), len(x) - w), w // 2)]
        ref = np.nanmax(L) if L else np.nan
    else:
        a, b = vmid; ref = db(x[int((a + 0.3 * (b - a)) * sr):int((a + 0.7 * (b - a)) * sr)])
    pre = x[max(int((tv - 0.15) * sr), 0):int(tv * sr)]
    hb = sosfiltfilt(butter(4, [2000, min(8000, 0.45 * sr)], 'bp', fs=sr, output='sos'), pre) if len(pre) > 50 else pre
    return dict(lead=tv - t_lab, pre=db(pre) - ref, pre_hf=db(hb) - ref)


def nus():
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        for i in range(1, len(P) - 1):
            if P[i - 1][2] in ('sil', 'sp') and P[i - 1][1] - P[i - 1][0] >= 0.3 and P[i][2] in CLS:
                vs = [q for q in P[i:i + 4] if CLS.get(q[2]) == 'vowel']
                if not vs: continue
                r = onset(x, sr, P[i][0], vs[0][1], (vs[0][0], vs[0][1]))
                if r: R.setdefault(CLS[P[i][2]], []).append(r)
    return R


if __name__ == '__main__':
    if sys.argv[1] == 'nus':
        R = nus()
        for c, rs in sorted(R.items(), key=lambda kv: -len(kv[1])):
            print('%-15s n %3d  voice - label %+5.0f ms   150 ms before the voice: %6.1f dB  (2-8 kHz %6.1f)' % (
                c, len(rs), 1000 * np.median([r['lead'] for r in rs]), np.nanmedian([r['pre'] for r in rs]), np.nanmedian([r['pre_hf'] for r in rs])))
    else:
        from scipy.io import wavfile
        for f in sys.argv[2:]:
            sr, x = wavfile.read(f) if f.endswith('.wav') else (44100, np.load(f))
            x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; x = x / (np.abs(x).max() + 1e-9)
            a = np.abs(x); t_lab = np.where(a > 10 ** (-60 / 20))[0][0] / sr
            r = onset(x, sr, t_lab + 0.15, min(len(x) / sr, t_lab + 1.5))
            print('%-40s %s' % (os.path.basename(f), r and 'voice at +%.0f ms after sound starts; 150 ms before the voice %.1f dB (2-8 kHz %.1f)' % (1000 * (r['lead'] + 0.15), r['pre'], r['pre_hf'])))

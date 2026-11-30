"""d57: snippet pack to find the sound the user hears in 'its fleece' and 'sweet ... twine'. Each piece: ours at normal
speed, ours at half speed (pitch kept), then the sung men's closest match (same phones) normal and half speed, a beep
between ours and theirs. Ours from renders/asr/D57A (today's default).
    python3 d57_snip.py   -> renders/listen_d57/snip/<n>_<piece>.mp3"""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
from scipy.signal import resample_poly
import d44_corpus as C
OUT = os.path.join(HERE, '..', 'renders', 'listen_d57', 'snip'); os.makedirs(OUT, exist_ok=True)
SR = 44100; PAD = 0.04
# piece: (our line, phone sequence to cut from ours (first match after t0), t0, singer phone sequence)
PIECES = [('its', 'm0', ['ih', 't', 's'], 2.7, ['ih', 't', 's']),
          ('ts_f', 'm0', ['t', 's', 'f'], 2.7, ['t', 's', 'f']),
          ('fleece', 'm0', ['f', 'l', 'iy', 's'], 2.7, ['f', 'l', 'iy']),
          ('its_fleece', 'm0', ['ih', 't', 's', 'f', 'l', 'iy', 's'], 2.7, ['t', 's', 'f']),
          ('sweet_start', 'sw', ['s', 'w', 'iy', 't'], 0.0, ['s', 'w', 'ih']),
          ('swans', 'sw', ['s', 'w', 'aa', 'n'], 0.8, ['s', 'w', 'aa']),
          ('sweet_wine', 'sw', ['s', 'w', 'iy', 't', 'w', 'ay', 'n'], 2.4, ['t', 'w'])]


def mono(x, sr):
    x = np.asarray(x, float); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = resample_poly(x, SR, sr)
    return x / (np.abs(x).max() + 1e-9) * 0.8


def find(ph, seq, t0=0.0):
    for i in range(len(ph) - len(seq) + 1):
        if ph[i][0] >= t0 - 1e-6 and [p[2] for p in ph[i:i + len(seq)]] == seq: return ph[i][0], ph[i + len(seq) - 1][1]
    return None


def slow(x):
    a = os.path.join(OUT, '_a.wav'); b = os.path.join(OUT, '_b.wav')
    wavfile.write(a, SR, (x * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-filter:a', 'atempo=0.5', b], check=True)
    y = wavfile.read(b)[1].astype(float) / 32767; os.remove(a); os.remove(b); return y


def singer(seq):
    for src in ('gt', 'nus'):
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] != 'sung': continue
            r = find(u['phones'], seq)
            if r and r[1] - r[0] < 0.8:
                try: x, sr = u['load']()
                except Exception: continue
                return u['id'], mono(np.asarray(x)[int((r[0] - PAD) * sr):int((r[1] + PAD) * sr)], sr)
    return None, None


beep = 0.2 * np.sin(2 * np.pi * 1000 * np.arange(int(0.08 * SR)) / SR)
gap = lambda s: np.zeros(int(s * SR))
if __name__ == '__main__':
    ours = {u['id'].split('/')[-1]: u for u in C.utterances('ours:D57A')}
    for n, (name, line, seq, t0, sseq) in enumerate(PIECES, 1):
        u = ours[line]; a, b = find(u['phones'], seq, t0); x, sr = u['load']()
        o = mono(np.asarray(x)[int((a - PAD) * sr):int((b + PAD) * sr)], sr)
        sid, s = singer(sseq)
        parts = [o, gap(0.5), slow(o), gap(0.6)]
        if s is not None: parts += [beep, gap(0.4), s, gap(0.5), slow(s)]
        w = os.path.join(OUT, '%d_%s.wav' % (n, name)); wavfile.write(w, SR, (np.concatenate(parts) * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'], check=True); os.remove(w)
        print('%d %-12s ours %.3f-%.3f  singer %s' % (n, name, a, b, sid), flush=True)

"""d57: before / after clips of the glottal brain candidate (stop-only, gb_cand.json). Each: A (D57A, today's default)
normal + half speed, beep, G (D57G) normal + half speed.   python3 d57_gbclips.py -> renders/listen_d57/gb/<n>_<word>.mp3"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
import subprocess, d44_corpus as C, d57_snip as S
OUT = os.path.join(HERE, '..', 'renders', 'listen_d57', 'gb'); os.makedirs(OUT, exist_ok=True)
P = [('sweet_wine', 'sw', ['s', 'w', 'iy', 't', 'w', 'ay', 'n'], 2.4), ('its_fleece', 'm0', ['ih', 't', 's', 'f', 'l', 'iy', 's'], 2.7),
     ('take', 'coat', ['t', 'ey', 'k'], 0.0), ('silent_night', 'm7', ['l', 'ah', 'n', 't', 'sil', 'n', 'ay', 't'], 0.0),
     ('is_calm', 'm7', ['ih', 'z', 'k', 'aa', 'm'], 0.0), ('the_quick', 'n0', ['dh', 'ah', 'k', 'w', 'ih', 'k'], 0.0),
     ('jumps_over', 'n0', ['ah', 'm', 'p', 's', 'ow'], 0.0)]
U = {t: {u['id'].split('/')[-1]: u for u in C.utterances('ours:' + t)} for t in ('D57A', 'D57G')}
for n, (name, line, seq, t0) in enumerate(P, 1):
    parts = []
    for t in ('D57A', 'D57G'):
        u = U[t][line]; a, b = S.find(u['phones'], seq, t0); x, sr = u['load']()
        o = S.mono(np.asarray(x)[int((a - S.PAD) * sr):int((b + S.PAD) * sr)], sr)
        parts += [o, S.gap(0.5), S.slow(o), S.gap(0.6)] + ([S.beep, S.gap(0.4)] if t == 'D57A' else [])
    w = os.path.join(OUT, '%d_%s.wav' % (n, name)); wavfile.write(w, S.SR, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'], check=True); os.remove(w)
    print(n, name, flush=True)

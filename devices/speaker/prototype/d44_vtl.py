"""d44: VocalTractLab (Birkholz; API 2.4.2, speaker JD3, male) as a reference synthesizer. Renders sung V-C-V items
(vowels a / i / u at 0.4 s, the consonant at a sung length) on one pitch, and writes renders/vtl/<TAG>/<item>.wav with
a .json holding the phones (from the segment durations) and the note, so d44_tokens.py can measure them as it measures
the singers and us. VTL's phoneme set is German SAMPA: no English r / w / th-voicing contrast; those are left out.
    python3 d44_vtl.py TAG [MIDI]"""
import os, sys, re, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import vocaltractlab_cython as V
from scipy.io import wavfile
SAMPA = {'p': 'p', 'b': 'b', 't': 't', 'd': 'd', 'k': 'k', 'g': 'g', 'f': 'f', 'v': 'v', 's': 's', 'z': 'z', 'sh': 'S',
         'zh': 'Z', 'th': 'T', 'm': 'm', 'n': 'n', 'ng': 'N', 'l': 'l', 'hh': 'h', 'y': 'j'}
VOW = {'aa': 'a:', 'iy': 'i:', 'uw': 'u:'}
CDUR = {'stop': 0.09, 'fric': 0.12, 'nasal': 0.10, 'h': 0.08, 'l': 0.08, 'y': 0.07}


def cdur(c):
    if c in 'p b t d k g'.split(): return CDUR['stop']
    if c in 'm n ng'.split(): return CDUR['nasal']
    if c == 'hh': return CDUR['h']
    if c in ('l', 'y'): return CDUR['l']
    return CDUR['fric']


def render(tag, midi=50.0):
    out = os.path.join(HERE, '..', 'renders', 'vtl', tag); os.makedirs(out, exist_ok=True)
    st = 12 * np.log2(440 * 2 ** ((midi - 69) / 12))       # VTL's f0 unit: semitones re 1 Hz
    n = 0
    for v in VOW:
        for c in SAMPA:
            item = '%s_%s_%s' % (v, c, v); seg = [('', 0.15), (VOW[v], 0.4), (SAMPA[c], cdur(c)), (VOW[v], 0.4), ('', 0.2)]
            sf = os.path.join(out, item + '.seg'); gf = os.path.join(out, item + '.ges')
            open(sf, 'w').write(''.join('name = %s; duration_s = %.3f;\n' % (p, d) for p, d in seg))
            try:
                V.phoneme_file_to_gesture_file(sf, gf)
                g = open(gf).read()
                T = sum(d for _, d in seg)
                g = re.sub(r'(<gesture_sequence type="f0-gestures" unit="st">).*?(</gesture_sequence>)',
                           lambda m: m.group(1) + '\n    <gesture value="%.3f" slope="0.000000" duration_s="%.3f" time_constant_s="0.030000" neutral="0" />\n  ' % (st, T + 0.1) + m.group(2), g, flags=re.S)
                open(gf, 'w').write(g)
                y = np.asarray(V.gesture_file_to_audio(gf), float)
            except Exception as e:
                print('fail', item, e); continue
            y = y / (np.abs(y).max() + 1e-9) * 0.89
            wavfile.write(os.path.join(out, item + '.wav'), 44100, (y * 32767).astype(np.int16))
            t = 0.0; ph = []
            for p, d in seg:
                ph.append((t, t + d, 'sil' if p == '' else (v if p == VOW[v] else c))); t += d
            json.dump({'phones': ph, 'notes': [(0.15, t - 0.2, midi)]}, open(os.path.join(out, item + '.json'), 'w'))
            n += 1
    print(tag, 'items', n)


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else 'VCV', float(sys.argv[2]) if len(sys.argv) > 2 else 50.0)

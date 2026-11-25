"""d44: our engine on d44_vtl.py's V-C-V items (same vowels, consonants, pitch; two notes of 0.5 s), for a like-for-like
comparison with VocalTractLab and the singers' tokens. -> renders/vtl/OURS_<TAG>/<item>.wav + .json (phones from the
plan), read as source 'vtl:OURS_<TAG>'.
    python3 d44_vcv_ours.py TAG [MIDI]"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault('SUITE_SET', '3')
import line_probe as LP, score as SC, lyrics as LY, d44_corpus as C
from scipy.io import wavfile
ARP = {'p': 'P', 'b': 'B', 't': 'T', 'd': 'D', 'k': 'K', 'g': 'G', 'f': 'F', 'v': 'V', 's': 'S', 'z': 'Z', 'sh': 'SH',
       'zh': 'ZH', 'th': 'TH', 'm': 'M', 'n': 'N', 'ng': 'NG', 'l': 'L', 'hh': 'HH', 'y': 'Y'}
VOW = {'aa': 'AA1', 'iy': 'IY1', 'uw': 'UW1'}

if __name__ == '__main__':
    tag = sys.argv[1]; midi = float(sys.argv[2]) if len(sys.argv) > 2 else 50.0
    out = os.path.join(HERE, '..', 'renders', 'vtl', 'OURS_' + tag); os.makedirs(out, exist_ok=True)
    for v in VOW:
        for c in ARP:
            item = '%s_%s_%s' % (v, c, v)
            if os.path.exists(os.path.join(out, item + '.json')): continue
            txt = 'a[%s] c[%s %s]' % (VOW[v], ARP[c], VOW[v]); N = [(midi, 0.5), (midi, 0.5)]
            try:
                y, fs, art = LP.render_ours(txt, N)
            except Exception as e:
                print('fail', item, e); continue
            y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
            wavfile.write(os.path.join(out, item + '.wav'), int(fs), (y * 32767).astype(np.int16))
            notes, vt, ev, Tend = SC.timeline(LY.parse(txt, N))
            json.dump({'phones': C.plan_phones(vt, ev, Tend), 'notes': C.plan_notes(notes)}, open(os.path.join(out, item + '.json'), 'w'))
    print(tag, 'done')

"""d75: our model sings the three excerpts (an octave down, crotchet = 60, as the men did), each lyric line its own
render (as the device renders a line), Row with its words, Dona / Caro on "la" (one syllable per note; the device sings
one note per syllable): per note the same level as d75_lines.notes_of (middle 60 %, dB re the song's median note), the
note's place known from the score. -> rows, coefficients (d75_lines.fit).
    python3 -I d75_model.py ['K=V,...']   (planner settings; empty = the defaults)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d74_model as M
import d75_lines as L

SHIFT = -12; BEAT = 1.0


def lines_of(score):
    out = []; cur = []
    for n in score:
        cur.append(n)
        if n[3]: out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def words(song, line, k0):
    if song == 'row':
        sy = L.ROW_TEXT.replace('/', ' ').replace('-', ' ').split()[k0:k0 + len(line)]
        # one sung syllable per note: the hyphenated parts as written (gent ly, mer ri ly) are spelled to sing as such
        sp = {'gent': 'gent{ˈdʒɛn}', 'ly': 'ly{tli}', 'mer': 'mer{ˈmɛ}', 'ri': 'ri{ɹɪ}'}
        out = [sp.get(w, w) for w in sy]
        return ' '.join('ly{li}' if w == 'ly' and (i == 0 or sy[i - 1] != 'gent') else o for i, (w, o) in enumerate(zip(sy, out)))
    return ' '.join(['la'] * len(line))


def sing_song(song, p=None):
    if p: M.set_params(p)
    rows = []; k0 = 0
    for line in lines_of(L.SCORES[song]):
        notes = [(m + SHIFT, b * BEAT) for m, b, s, l in line]
        os.chdir(M.PROTO)
        try:
            y, sr, art, _ = M.voice.sing(words(song, line, k0), notes)
        finally:
            os.chdir(M.cwd)
        y = np.asarray(y, float)
        ed = np.r_[0.0, np.cumsum([d for m, d in art['notes']])]; vts = [t for t, v in art['vowel_targets']]
        for i, (m, b, s, l) in enumerate(line):
            d = b * BEAT; a_, b_ = ed[i], ed[i + 1]
            t0 = next((t for t in vts if a_ - 1e-6 <= t < b_), a_); t1 = min(b_, t0 + d)   # the sung vowel to the note's end
            q = 0.2 * (t1 - t0); seg = y[int((t0 + q) * sr): int((t1 - q) * sr)]
            rows.append(dict(k=k0 + i, db=float(10 * np.log10(np.mean(seg ** 2) + 1e-20)), st=float(m + SHIFT), dur=d,
                             stress=(s if song == 'row' else None), last=l, song=song))
        k0 += len(line)
    md = np.median([r['db'] for r in rows]); ms = np.median([r['st'] for r in rows])
    for r in rows: r['db'] -= md; r['st'] -= ms
    return rows


def coefficients(p=None):
    rows = sum((sing_song(s, p) for s in sorted(L.SCORES)), [])
    return {'all': L.fit(rows, sorted(L.SCORES)), 'row': L.fit([r for r in rows if r['song'] == 'row'], ['row'])}, rows


if __name__ == '__main__':
    p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[1].split(','))} if len(sys.argv) > 1 and sys.argv[1] else None
    co, rows = coefficients(p)
    print(json.dumps({k: {a: round(b, 2) for a, b in v.items()} for k, v in co.items()}))
    print([(r['song'], r['k'], round(r['db'], 1)) for r in rows if r['song'] == 'row'])

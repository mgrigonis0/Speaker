"""Phase M1: sung vs read phone durations from NUS-48E (12 singers, same lyrics sung and read, hand phone labels).

Fit group = the 6 male singers; held-out group = the 6 female singers (only compared, never used to set numbers).
Input: label files fetched with tools/remote_zip.py into $NUS_DIR (default /home/claude/data/nus), named
<SINGER>_<sing|read>_<song>.txt, lines "t0 t1 phone" (CMU ARPAbet, lower case, 'sil'/'sp' pauses).
Output: renders/m1_nus_durations.json (+ printed table)."""
import os, sys, glob, json, difflib
import numpy as np

NUS = os.environ.get('NUS_DIR', '/home/claude/data/nus')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'renders', 'm1_nus_durations.json')
# sex from each singer's median read F0 (measured 2026-11-03: men 114-130 Hz, women 215-266 Hz)
MALE = ['JLEE', 'JTAN', 'KENN', 'SAMF', 'VKOW', 'ZHIY']
FEMALE = ['ADIZ', 'MCUR', 'MPOL', 'MPUR', 'NJAT', 'PMAR']
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw', 'ax'}
CLS = {}
for p in 'p t k'.split(): CLS[p] = 'stop_vl'
for p in 'b d g'.split(): CLS[p] = 'stop_vd'
for p in 'ch jh'.split(): CLS[p] = 'affric'
for p in 'f th s sh hh'.split(): CLS[p] = 'fric_vl'
for p in 'v dh z zh'.split(): CLS[p] = 'fric_vd'
for p in 'm n ng'.split(): CLS[p] = 'nasal'
for p in 'l r'.split(): CLS[p] = 'liquid'
for p in 'w y'.split(): CLS[p] = 'glide'
PAUSE = {'sil', 'sp', ''}


def load(path):
    out = []
    for ln in open(path):
        f = ln.split()
        if len(f) < 3: continue
        t0, t1, ph = float(f[0]), float(f[1]), f[2].lower().strip('012')
        out.append((ph, t1 - t0))
    return out


def tokens(seq):
    """phones with their class, position and neighbouring vowel durations."""
    out = []
    for i, (ph, d) in enumerate(seq):
        if ph in PAUSE: continue
        prv = seq[i - 1][0] if i > 0 else 'sil'
        nxt = seq[i + 1][0] if i + 1 < len(seq) else 'sil'
        if ph in VOW:
            cls, pos = 'vowel', '-'
        else:
            cls = CLS.get(ph, 'other')
            pv, nv = prv in VOW, nxt in VOW
            pos = 'VCV' if (pv and nv) else 'CV' if nv else 'VC' if pv else 'CC'
        vnext = seq[i + 1][1] if nxt in VOW else None
        out.append(dict(ph=ph, cls=cls, pos=pos, d=d, vnext=vnext))
    return out


def pair(sung, read):
    """align sung and read phone strings of the same lyric; return (sung_token, read_token) for equal phones."""
    a = [t['ph'] for t in sung]; b = [t['ph'] for t in read]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            out.append((sung[blk.a + k], read[blk.b + k]))
    return out


def q(x):
    x = np.asarray(x, float)
    if len(x) == 0: return None
    return dict(n=int(len(x)), med=round(float(np.median(x)), 4), p25=round(float(np.percentile(x, 25)), 4),
                p75=round(float(np.percentile(x, 75)), 4))


def group(singers):
    sung, rd, pairs = [], [], []
    for s in singers:
        for f in sorted(glob.glob(os.path.join(NUS, '%s_sing_*.txt' % s))):
            song = f.rsplit('_', 1)[1]
            ts = tokens(load(f)); sung += ts
            fr = os.path.join(NUS, '%s_read_%s' % (s, song))
            if os.path.exists(fr):
                tr = tokens(load(fr)); rd += tr; pairs += pair(ts, tr)
    return sung, rd, pairs


def stats(sung, rd, pairs):
    R = {}
    keys = sorted({(t['cls'], t['pos']) for t in sung if t['cls'] not in ('other',)})
    for c, p in keys:
        S = [t['d'] for t in sung if t['cls'] == c and t['pos'] == p]
        D = [t['d'] for t in rd if t['cls'] == c and t['pos'] == p]
        ratio = [a['d'] / b['d'] for a, b in pairs if a['cls'] == c and a['pos'] == p and b['d'] > 0]
        if len(S) < 10: continue
        R['%s|%s' % (c, p)] = dict(sung=q(S), read=q(D), ratio=q(ratio))
    for ph in ['r', 'l', 'w', 'y', 'm', 'n', 's', 't', 'd', 'b', 'k', 'hh']:
        S = [t['d'] for t in sung if t['ph'] == ph and t['pos'] == 'CV']
        D = [t['d'] for t in rd if t['ph'] == ph and t['pos'] == 'CV']
        if len(S) >= 10: R['phone:%s|CV' % ph] = dict(sung=q(S), read=q(D))
    # does an onset consonant stretch with its note? slope of consonant vs following-vowel duration (sung)
    sl = {}
    for c in ['stop_vl', 'stop_vd', 'fric_vl', 'nasal', 'liquid', 'glide']:
        xy = [(t['vnext'], t['d']) for t in sung if t['cls'] == c and t['pos'] == 'CV' and t['vnext']]
        if len(xy) < 20: continue
        x, y = np.array(xy).T
        b = np.polyfit(x, y, 1)
        sl[c] = dict(n=len(x), slope=round(float(b[0]), 4), at_0p3s=round(float(np.polyval(b, 0.3)), 4),
                     at_1p0s=round(float(np.polyval(b, 1.0)), 4), r=round(float(np.corrcoef(x, y)[0, 1]), 3))
    R['stretch_with_vowel'] = sl
    V = [t['d'] for t in sung if t['cls'] == 'vowel']; Vr = [t['d'] for t in rd if t['cls'] == 'vowel']
    R['vowel'] = dict(sung=q(V), read=q(Vr))
    return R


def main():
    res = {'source': 'NUS-48E (Duan et al. 2013), Zenodo 19595152; hand phone labels', 'fit': 'male', 'held_out': 'female'}
    for name, sing in (('male', MALE), ('female', FEMALE)):
        res[name] = stats(*group(sing))
    # held-out check: male median inside the female inter-quartile range?
    chk = {}
    for k, v in res['male'].items():
        if not isinstance(v, dict) or 'sung' not in v or k not in res['female']: continue
        m, f = v['sung'], res['female'][k]['sung']
        chk[k] = dict(male_med=m['med'], female_med=f['med'], female_iqr=[f['p25'], f['p75']],
                      inside=bool(f['p25'] <= m['med'] <= f['p75']), diff_pct=round(100 * (m['med'] / f['med'] - 1), 1))
    res['held_out_check'] = chk
    json.dump(res, open(OUT, 'w'), indent=1)
    print('%-22s %24s %24s %16s' % ('class|pos', 'male sung med [IQR] n', 'female sung med', 'read med (m)'))
    for k, v in res['male'].items():
        if not isinstance(v, dict) or 'sung' not in v: continue
        s, r = v['sung'], v['read']; f = res['female'].get(k, {}).get('sung')
        print('%-22s %6.3f [%5.3f-%5.3f] %4d %8s %s %10s  ratio %s' % (
            k, s['med'], s['p25'], s['p75'], s['n'], ('%.3f' % f['med']) if f else '-',
            ('in' if chk.get(k, {}).get('inside') else 'OUT') if f else '', ('%.3f' % r['med']) if r else '-',
            ('%.2f' % v['ratio']['med']) if v.get('ratio') else '-'))
    print('stretch (male):', json.dumps(res['male']['stretch_with_vowel']))
    print('stretch (female):', json.dumps(res['female']['stretch_with_vowel']))
    n_in = sum(c['inside'] for c in chk.values())
    print('held-out: %d / %d male medians inside the female IQR' % (n_in, len(chk)))


if __name__ == '__main__':
    main()

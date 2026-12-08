"""sp1: from the prepared utterances (sp_prep) to model inputs and targets.
Per phone: identity and neighbours (+-2), stress, place in the word, the phrase (words between punctuation) and the
sentence, the punctuation that ends its phrase (',' '.' '?' ...). Per 5 ms frame: the phone's inputs + where in the
phone the frame sits. Targets per frame: coded spectral envelope (60), log f0 (interpolated) + voiced flag, coded
aperiodicity; per phone: log duration (frames).
    python3 -I sp_data.py  -> /home/claude/data/sp/train.pkl"""
import os, sys, json, glob, pickle
import numpy as np
PH = ['sil', 'pau'] + 'P B T D K G F V TH DH S Z SH ZH HH CH JH M N NG L R W Y AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()
PI = {p: i for i, p in enumerate(PH)}
PUN = {'': 0, ',': 1, ';': 1, ':': 1, '.': 2, '!': 2, '?': 3}
FP = 0.005
_CMU = None


def stresses(word):
    """the CMU dictionary's stress per phone (0 / 1 / 2; -1 for consonants); lyrics.pron drops the digits"""
    global _CMU
    import re as _re
    if _CMU is None:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype')); import lyrics as LY; _CMU = LY._cmu()
    w = _re.sub(r"[^a-z']", '', word.lower().replace('-', ''))
    for k in (w, w.strip("'"), w.replace("'", '')):
        if k in _CMU: return [int(p[-1]) if p[-1].isdigit() else -1 for p in _CMU[k][0]]
    return None
NF = 15     # numeric phone features (below)
# yes / no questions rise, wh-questions mostly fall: f[14] marks the last phrase of a sentence that ends in '?' and starts
# with an auxiliary verb
AUX = set('is are am was were do does did can could will would shall should may might must have has had wo ca'.split())


def phone_table(seg, words, n_frames):
    """-> list of phones [(id, numeric feats, start frame, end frame)], with sil at the ends"""
    nw = len(words)
    # phrases: words up to and including one with punctuation
    ph_of_w, pend, k = [], [], 0
    for i, (w, pu) in enumerate(words):
        ph_of_w.append(k)
        if pu or i == nw - 1: pend.append(i); k += 1
    nph = k
    end_of = {}
    for pi in range(nph):
        ws = [i for i in range(nw) if ph_of_w[i] == pi]; end_of[pi] = (ws[0], ws[-1], PUN.get(words[ws[-1]][1], 0))
    ST = [stresses(w) for w, _ in words]
    for q in seg:
        if q['p'] != 'pau' and ST[q['w']] is not None and q['wpos'] < len(ST[q['w']]): q['stress'] = ST[q['w']][q['wpos']]
    yn = set()
    s0 = 0
    for i, (w, pu) in enumerate(words):
        if pu in ('.', '!', '?') or i == nw - 1:
            if pu == '?' and words[s0][0] in AUX: yn.add(ph_of_w[i])
            s0 = i + 1
    rows = []
    t0 = int(round(seg[0]['s'] / FP)) if seg else 0
    if t0 > 0: rows.append(['sil', None, 0, t0])
    for q in seg:
        rows.append([q['p'], q, int(round(q['s'] / FP)), int(round(q['e'] / FP))])
    if rows[-1][3] < n_frames: rows.append(['sil', None, rows[-1][3], n_frames])
    # fix overlaps / zero lengths
    for i in range(1, len(rows)):
        rows[i][2] = max(rows[i][2], rows[i - 1][3])
    rows = [r for r in rows if r[3] > r[2]]
    out = []
    for i, (p, q, a, b) in enumerate(rows):
        f = np.zeros(NF, np.float32)
        if q is not None:
            wi = q['w']; pi = ph_of_w[wi]; w0, w1, pt = end_of[pi]
            f[0:4] = [q['stress'] == 0, q['stress'] == 1, q['stress'] == 2, q['p'] == 'pau']
            f[4] = q['wpos'] == 0; f[5] = q['wpos'] == q['wlen'] - 1 if q['wlen'] else 1
            f[6] = (wi - w0) / max(1, w1 - w0); f[7] = min(w1 - wi, 10) / 10
            f[8:11] = [pt == 1, pt == 2, pt == 3]
            f[11] = pi / max(1, nph - 1); f[12] = pi == nph - 1; f[13] = min(w1 - w0 + 1, 20) / 20; f[14] = pi in yn
        out.append((PI[p], f, a, b))
    return out


def ctx_ids(tab):
    ids = [t[0] for t in tab]; n = len(ids); pad = lambda j: ids[j] if 0 <= j < n else 0
    return np.array([[pad(i - 2), pad(i - 1), ids[i], pad(i + 1), pad(i + 2)] for i in range(n)], np.int64)


def frames(tab):
    """frame -> phone index, and position features (rel pos, frames from start / to end scaled, log phone length)"""
    n = tab[-1][3]; idx = np.zeros(n, np.int64); pos = np.zeros((n, 4), np.float32)
    for i, (_, _, a, b) in enumerate(tab):
        L = b - a; k = np.arange(L)
        idx[a:b] = i; pos[a:b, 0] = (k + 0.5) / L; pos[a:b, 1] = np.minimum(k, 40) / 40; pos[a:b, 2] = np.minimum(L - 1 - k, 40) / 40; pos[a:b, 3] = np.log(L) / 4
    return idx, pos


def main():
    S = {}
    for f in glob.glob('/home/claude/data/sp/speakers_*.json'):
        for k, v in json.load(open(f)).items():
            s = S.setdefault(k, dict(dur=0, f0=[])); s['dur'] += v['dur']; s['f0'] += v['f0']
    sex = {}
    for k, v in S.items():
        m = float(np.median(v['f0'])) if v['f0'] else 0
        sex[k] = 'male' if 60 < m < 150 else ('female' if m > 170 else None)
    spk = sorted(k for k in sex if sex[k]); SI = {k: i for i, k in enumerate(spk)}
    U = []
    for f in sorted(glob.glob('/home/claude/data/sp/feat/*.npz')):
        d = np.load(f, allow_pickle=False); sid = str(d['spk'])
        if sid not in SI: continue
        seg = json.loads(str(d['seg'])); words = [tuple(w) for w in json.loads(str(d['words']))]
        f0 = d['f0']; n = min(len(f0), len(d['mgc']))
        if not seg or int(round(seg[-1]['e'] / FP)) >= n: continue
        tab = phone_table(seg, words, n)
        idx, pos = frames(tab); n = len(idx)
        v = f0[:n] > 0
        if v.sum() < 10: continue
        lf = np.log(np.maximum(f0[:n], 1)); t = np.arange(n); lf = np.interp(t, t[v], lf[v]).astype(np.float32)
        U.append(dict(id=os.path.basename(f)[:-4], spk=SI[sid], ctx=ctx_ids(tab), pf=np.stack([t_[1] for t_ in tab]),
                      dur=np.array([t_[3] - t_[2] for t_ in tab], np.float32), idx=idx, pos=pos,
                      y=np.concatenate([d['mgc'][:n], lf[:, None], v[:, None].astype(np.float32), d['bap'][:n]], 1).astype(np.float32)))
    Y = np.concatenate([u['y'] for u in U]); mu = Y.mean(0); sd = Y.std(0) + 1e-6; mu[61] = 0; sd[61] = 1
    nm = {s: sum(1 for k in spk if sex[k] == s) for s in ('male', 'female')}
    print('utterances %d, speakers %d (men %d, women %d), hours %.1f' % (len(U), len(spk), nm['male'], nm['female'], len(Y) * FP / 3600))
    pickle.dump(dict(U=U, spk=spk, sex=[sex[k] for k in spk], mu=mu, sd=sd, PH=PH), open('/home/claude/data/sp/train.pkl', 'wb'))


if __name__ == '__main__':
    main()

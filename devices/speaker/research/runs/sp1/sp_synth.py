"""sp1 stage E: text -> an average man's / woman's speech (the trained networks + WORLD).
    python3 -I sp_synth.py OUT_PREFIX ["text"] [GV=1]   -> OUT_PREFIX_man.wav, OUT_PREFIX_woman.wav
GV (global variance, Toda & Tokuda 2007): a network trained on squared error predicts the mean of what speakers do, so
its tracks are flatter than any real one (the muffled, buzzy "average voice"). The postfilter scales each track's
movement around its utterance mean to the real speakers' typical spread (per sex, measured on the training set)."""
import os, sys, re, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, HERE); sys.path.insert(0, PROTO)
import torch, pyworld as pw
from scipy.io import wavfile
import sp_train as TR, sp_data as SD, sp_prep as PP
import lyrics as LY
TEXT = ('Joy measured the thick beige rug with a yellow ruler, then she pushed it toward the window. '
        'Could you bring the cheap vase, or should I wait in the garage? Pat\'s fresh hot soup was nearly finished by noon.')
FS = 24000; FFT = pw.get_cheaptrick_fft_size(FS)


def gv_stats(sex):
    f = '/home/claude/data/sp/gv_%s.npy' % sex
    if os.path.exists(f): return np.load(f)
    V = [u['y'].var(0) for u, s in ((u, TR.D['sex'][u['spk']]) for u in TR.D['U']) if s == sex]
    g = np.median(np.array(V), 0); np.save(f, g); return g


def plan(text):
    wd = PP.words_of(text); seg = []
    for wi, (w, pu) in enumerate(wd):
        pr = LY.pron(w)
        for j, p in enumerate(pr):
            st = int(p[-1]) if p[-1].isdigit() else -1
            seg.append(dict(p=re.sub(r'\d', '', p), stress=st, w=wi, wpos=j, wlen=len(pr), punct=pu if j == len(pr) - 1 else ''))
        if pu and wi < len(wd) - 1: seg.append(dict(p='pau', stress=-1, w=wi, wpos=-1, wlen=0, punct=pu))
    for i, q in enumerate(seg): q['s'] = 0.2 + 0.1 * i; q['e'] = q['s'] + 0.1      # placeholder times: only the order matters here
    return wd, seg


def synth(text, sex, gv=True, rate=1.0):
    dm = TR.Dur(); dm.load_state_dict(torch.load('/home/claude/data/sp/dur.pt')); dm.eval()
    am = TR.Ac(); am.load_state_dict(torch.load('/home/claude/data/sp/ac.pt')); am.eval()
    ids = [i for i, s in enumerate(TR.D['sex']) if s == sex]
    wd, seg = plan(text); n0 = int(round((seg[-1]['e'] + 0.3) / SD.FP))
    tab = SD.phone_table(seg, wd, n0); ctx = torch.tensor(SD.ctx_ids(tab))[None]; pf = torch.tensor(np.stack([t[1] for t in tab]))[None]
    with torch.no_grad():
        ed = dm.inp.se.weight[ids].mean(0, keepdim=True); ea = am.inp.se.weight[ids].mean(0, keepdim=True)
        ld = dm(ctx, pf, ed)[0].numpy()
    dur = np.maximum(1, np.round(np.exp(ld) / rate)).astype(int); dur[0] = int(0.15 / SD.FP); dur[-1] = int(0.3 / SD.FP)
    tab2, a = [], 0
    for (p, f, _, _), L in zip(tab, dur): tab2.append((p, f, a, a + L)); a += L
    idx, pos = SD.frames(tab2)
    with torch.no_grad():
        out = am(ctx, pf, torch.tensor(idx)[None], torch.tensor(pos)[None], ea)[0]
    y = (out * TR.SD + TR.MU).numpy().astype(np.float64); voiced = torch.sigmoid(out[:, 61]).numpy() > 0.5
    if gv:
        g = gv_stats(sex)
        for k in list(range(1, 60)) + [60]:                         # not the energy term (0)
            m = y[:, k].mean(); s = y[:, k].std() + 1e-9
            y[:, k] = m + (y[:, k] - m) * min(3.0, np.sqrt(g[k]) / s)
    f0 = np.where(voiced, np.exp(y[:, 60]), 0.0)
    sp = pw.decode_spectral_envelope(np.ascontiguousarray(y[:, :60]), FS, FFT)
    ap = pw.decode_aperiodicity(np.ascontiguousarray(np.clip(y[:, 62:], -60, 0)), FS, FFT)
    w = pw.synthesize(f0, sp, ap, FS, SD.FP * 1000)
    return w / (np.abs(w).max() + 1e-9) * 0.8, dict(dur=dur.tolist(), phones=[TR.D['PH'][t[0]] for t in tab], f0=f0)


if __name__ == '__main__':
    pre = sys.argv[1]; text = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else TEXT; gv = (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'
    for sex, name in (('male', 'man'), ('female', 'woman')):
        w, info = synth(text, sex, gv)
        wavfile.write('%s_%s.wav' % (pre, name), FS, (w * 32767).astype(np.int16))
        f0 = info['f0']; print(name, 'length %.1f s, median f0 %.0f Hz' % (len(w) / FS, np.median(f0[f0 > 0])), flush=True)

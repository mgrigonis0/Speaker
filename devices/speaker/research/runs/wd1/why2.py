"""wd1: which part of a real singer's moving tone brings ours close. The donor's WORLD tone, phoneme by phoneme stretched to our timing, put on our
notes whole and in parts; the donor is left out of the comparison set. python3 why2.py SEX RENDER.wav OUTDIR DONOR"""
import sys, os, json, numpy as np
import why as W, near as NR, soundfile as sf, pyworld as pw, scipy.ndimage as nd
sex, f, out, don = sys.argv[1:5]; os.makedirs(out, exist_ok=True); SR = W.SR; r = W.refs(sex)[don]; x, sr = sf.read(f); f0, S, A = W.ana(x, sr); S = 10 * np.log10(S + 1e-14); S = W.norm(S, f0 > 0); r['s'] = W.norm(r['s'], r['f'] > 0)
ph = NR.align(f); j = json.load(open(NR.D + 'd105/vs_%s_straight.json' % don))['phrases'][0]; q = j['ph']; n = len(f0); t = np.arange(n) * .005; m = np.zeros(n)
kn = [(a[2], b[2] - j['t0']) for a, b in zip(ph, q)] + [(ph[-1][3], q[len(ph) - 1][3] - j['t0'])]; a, b = np.array(kn).T; m = np.interp(t, a, b) + np.minimum(0, t - a[0]) + np.maximum(0, t - a[-1]) * .3; i = np.clip((m / .005).round().astype(int), 0, len(r['f']) - 1)
T = r['s'][i].astype(float); AT = r['a'][i].astype(float); ft = r['f'][i].astype(float); lv = lambda S: 10 * np.log10((10 ** (S[:, 5:370] / 10)).sum(1, keepdims=True) + 1e-9); g = lambda S, w: nd.gaussian_filter1d(S, w, axis=0); sf_ = lambda S, w: nd.gaussian_filter1d(S, w, axis=1)
v = (f0 > 0) & (ft > 0); fr = f0.copy(); fr[v] = ft[v] * np.exp(np.median(np.log(f0[v] / ft[v]))) ; V = dict(
 a_same=(f0, S, A), b_all_real=(ft, T, AT), c_tone=(f0, T, A), d_tone_breath=(f0, T, AT), e_loudness=(f0, S - lv(S) + lv(T), A), f_tone_not_loudness=(f0, T - lv(T) + lv(S), A), g_tone_slow=(f0, g(T, 12), A),
 h_tone_broad=(f0, sf_(T, 40), A), i_our_broad_real_detail=(f0, sf_(S, 40) + T - sf_(T, 40), A), j_pitch=(ft, S, A), k_our_slow_real_fast=(f0, g(S, 12) + T - g(T, 12), A))
if len(sys.argv) > 5:                                                  # second round: which grain of the real tone matters
    V = dict(l_calm10ms=(f0, g(T, 2), A), l_calm20ms=(f0, g(T, 4), A), l_calm35ms=(f0, g(T, 7), A), m_smooth_100Hz=(f0, sf_(T, 5), A), m_smooth_215Hz=(f0, sf_(T, 10), A), m_smooth_430Hz=(f0, sf_(T, 20), A),
     n_our_430_real_finer=(f0, sf_(S, 20) + T - sf_(T, 20), A), n_our_215_real_finer=(f0, sf_(S, 10) + T - sf_(T, 10), A), n_real_215_our_finer=(f0, sf_(T, 10) + S - sf_(S, 10), A))
if len(sys.argv) > 5 and sys.argv[5] == 'where':                         # third round: where in time the real tone matters
    VO = 'AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split(); LN = W.lab5(ph, n); isv = np.isin(LN, VO); ed = np.zeros(n)
    for a in ph[1:]: ed[np.abs(t - a[2]) < .05] = 1
    mk = lambda c: nd.gaussian_filter1d(np.asarray(c, float), 1.5)[:, None]; mix = lambda c: (f0, S * (1 - mk(c)) + T * mk(c), A * (1 - mk(c)) + AT * mk(c)); on = lambda *p: np.isin(LN, p)
    V = dict(p_vowels=mix(isv), p_vowel_middles=mix(isv & (ed == 0)), p_consonants=mix(~isv), p_edges=mix(ed), p_edges_cons=mix((ed > 0) | ~isv), p_R=mix(on('R')), p_hard=mix(on(*'S T D B JH DH'.split())), p_NLMY=mix(on('N', 'L', 'M', 'Y')))
if len(sys.argv) > 5 and sys.argv[5] == 'vowel':                         # fourth round: what of the real tone matters inside vowels (all of the vowel's frames)
    VO = 'AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split(); LN = W.lab5(ph, n); isv = np.isin(LN, VO); mk = nd.gaussian_filter1d(isv.astype(float), 1.5)[:, None]; mx = lambda S1, A1=A: (f0, S * (1 - mk) + S1 * mk, A * (1 - mk) + A1 * mk)
    def frozen(X):
        Y = X.copy()
        for p, w, a, b, _ in ph:
            if p in VO: i0, i1 = int(a / .005), int(b / .005); c = slice(i0 + (i1 - i0) // 4, i1 - (i1 - i0) // 4); Y[i0:i1] = X[c].mean(0)
        return Y
    ls, lt = lv(S), lv(T); FS, FT = frozen(S), frozen(T)
    V = dict(q_real=mx(T), q_real_frozen=mx(FT - lv(FT) + ls), q_real_mean_our_moves=mx(S + FT - FS), q_our_mean_real_moves=mx(FS + T - FT), q_ours_frozen=mx(FS - lv(FS) + ls), q_real_low=mx(np.where(np.arange(S.shape[1]) * SR / 2048 < 1500, T, S)), q_real_high=mx(np.where(np.arange(S.shape[1]) * SR / 2048 >= 1500, T, S)),
     q_real_above4k=mx(np.where(np.arange(S.shape[1]) * SR / 2048 >= 4000, T, S)))
fs = []
for k, (f1, S1, A1) in V.items():
    y = pw.synthesize(np.ascontiguousarray(f1, float), np.ascontiguousarray(10 ** (S1 / 10), float), np.ascontiguousarray(np.clip(A1, 1e-6, 1), float), SR); w = '%s/%s.wav' % (out, k); sf.write(w, .8 * y / np.abs(y).max(), SR); json.dump(ph, open(w[:-4] + '.ph.json', 'w')); fs.append(w)
NR.near(sex, fs, exclude=(don,))

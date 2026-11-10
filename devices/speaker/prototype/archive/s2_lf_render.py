"""S2n listening test: a standard LF source (Fant 1995, Rd) driving our sung /a/ tract (S1 network, closed glottis,
no fold physics), following the pitch and level contour of a singer render. Separates source from tract by ear."""
import sys, numpy as np, parselmouth
sys.path.insert(0, '.')
import phys_tract as PT, phys_glottis as G, vt_model as V, singer as S
from tube_engine import lf_params, lf_value

def render(ref_npy, Rd=1.0, out_name='s2n_lf_through_tract'):
    y = np.load(ref_npy); fs = 44100
    p = parselmouth.Sound(y, fs).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=400)
    tf = p.xs(); f0 = p.selected_array['frequency']
    v = f0 > 0; f0i = np.interp(np.arange(len(y)) / fs, tf[v], f0[v])
    h = 441; env = np.sqrt(np.convolve(y ** 2, np.ones(h) / h, 'same'))           # 10 ms rms envelope
    FS = PT.FS_INT; n = len(y) * 4
    t44 = np.arange(len(y)) / fs; t = np.arange(n) / FS
    f0s = np.interp(t, t44, f0i); envs = np.interp(t, t44, env)
    pr = lf_params(Rd); ph = np.cumsum(f0s / FS) % 1.0
    d = np.array([lf_value(x, *pr) for x in ph])                                    # flow derivative, per period
    u = np.cumsum(d) / FS * f0s                                                      # flow (arbitrary units)
    u -= np.convolve(u, np.ones(4096) / 4096, 'same')                               # drop drift
    u -= u.min(); src = u * envs / (envs.max() + 1e-12)
    A, L = V.sung('aa'); arr, keys = PT.build_voice(A, L, sub=True)
    out, _, _ = PT.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                            arr['bt'], arr['bA'], arr['blen'], n, keys['tract'][0], src, np.zeros(n), 8 * 980.0,
                            keys['tract'][len(keys['tract']) // 2], keys.get('lip_b', -1))
    z = G.to44(out); z = z / np.max(np.abs(z)) * 0.8
    S.save(z, out_name + '.wav'); np.save(f'out/{out_name}.npy', z)
    return z

if __name__ == '__main__':
    render('out/s2l_aa_plain.npy')

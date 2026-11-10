"""Routine 1 (2026-11-02, Stage B audit): are the vowels the singer actually plays in the lyric the fitted ones?
For each lyric vowel compare F1-F3 of
  mri_sung : the MRI vowel with the singer's lower tract (vt_model.sung), at its own length (the fair target)
  fit_sung : the Story-fitted vowel with the singer's lower tract, at its own length (what the fit promised)
  played   : what singer.sing gets: before the fix the shape squeezed onto one phrase length art['L']; after the fix
             (2026-11-02) the frame on the simulation grid (art['n_grid'] sections) at its own length
Usage (from prototype/): python3 r1b_sung_vowels.py   -> ../renders/r1b_sung_vowels.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import articulate as AR, vt_model as V
import phys_tract as P
N = 1 << 17


def formants(A, L, n=3):
    """as sb_story_check.formants (copied: importing that script reruns its fit and rewrites story_q.json)"""
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
    src = np.zeros(N); src[0] = P.FS_INT
    out = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                     arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)[0]
    f = np.fft.rfftfreq(N, 1 / P.FS_INT); H = 20 * np.log10(np.abs(np.fft.rfft(out)) + 1e-20)
    pk = [p[0] for p in P.peaks(f, H, 100, 4000, n)]
    return pk + [float('nan')] * (n - len(pk))

def run(save=True):
    art = AR.build(AR.LYRIC, 100)
    Lp = float(art['L'])
    R = dict(phrase_length=round(Lp, 2), vowels={})
    for v in sorted(set(art['note_vowels']) | {'ih', 'aa'}):
        Am, Lm = V.sung(v)
        A2, L2 = AR.vowel_area(v)
        Ap, Lpl = AR.vowel_area(v, art['n_grid']) if 'n_grid' in art else (A2, Lp)
        fm = formants(Am, Lm); ff = formants(A2, L2); fp = formants(Ap, Lpl)
        e_fit = [round(100 * (a - b) / b, 1) for a, b in zip(ff, fm)]
        e_play = [round(100 * (a - b) / b, 1) for a, b in zip(fp, fm)]
        R['vowels'][v] = dict(own_length=round(L2, 2), mri_length=round(Lm, 2), mri_sung=[round(x) for x in fm],
                              fit_sung=[round(x) for x in ff], played=[round(x) for x in fp], err_fit=e_fit, err_played=e_play)
        print(v, 'L own', round(L2, 2), 'phrase', round(Lp, 2), 'MRI', [round(x) for x in fm], 'fit err', e_fit, 'played err', e_play, flush=True)
    if save:
        json.dump(R, open('../renders/r1b_sung_vowels.json', 'w'), indent=1)
    return R


if __name__ == '__main__':
    run()

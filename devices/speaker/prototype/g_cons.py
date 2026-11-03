"""Slice 1 step 3: consonants as articulator targets on the geometric model (reference person S4).

A consonant moves only the articulators it needs; the rest stay where the vowel context has them (coarticulation).
Places come from the anatomy (the outer wall of g_tract, arc length s from its front end, behind the incisors):
  dental = the front-most wall point (s 0.1); alveolar s = 0.6 cm; postalveolar s = 1.6 cm; velar = the wall point nearest the
  tongue body inside s 4-6.5 cm (the dorsum rises where it is: /k/ is fronted next to front vowels, as in speech).
  The front of this wall is rough (the back of the teeth is not traced): declared approximation.
Constriction sizes: Story 2005 Table I / II areas (published) turned into gaps with the same published rules the
tract uses (Baer 1991: oral A = 1.27 S^1.40, lips A = 2.0 h^1.97): s / sh / th 0.05 cm^2 -> 0.10 cm gap; f 0.1 cm^2 at
the lips -> h 0.22 cm; l 0.1 cm^2 (Story's lateral) at the ridge -> 0.16 cm; stops / nasals: contact (0.1 cm into the
wall). Tongue moves (declared geometric rules): tip / blade targets as below, the blade sits 1 cm behind the tip, 0.4 cm
below the wall; for velars the whole tongue (body, blade, tip) shifts until the body circle touches the wall.
/r/ and /j/: fitted to acoustic targets with the posture prior (as g_vowels): r F2 960-1050, F3 1500-1710 (VocalSet
"row"); j F2 1575-1817. /w/: /u/ with the lips narrowed to 0.07 cm^2 (the earlier glide relation, Espy-Wilson 1992).
Output: renders/g_cons.json (r, j fits). Run: python3 g_cons.py fit"""
import os, sys, json
import numpy as np
import g_tract as GTR, g_vowels as GV, g_tongue as GT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'renders', 'g_cons.json')
ORAL, LIPS = GTR.ORAL, GTR.LIPS
gap_oral = lambda a: (a / ORAL[0]) ** (1 / ORAL[1])
h_lips = lambda a: (a / LIPS[0]) ** (1 / LIPS[1])
S_DENT, S_ALV, S_POST, S_VEL = 0.1, 0.6, 1.6, (4.0, 6.5)
CONTACT = -0.1
PLACE = {   # consonant -> (place, gap cm or 'lips' h)
    'b': ('lips', 0.0), 'p': ('lips', 0.0), 'm': ('lips', 0.0),
    'f': ('lips', h_lips(0.1)), 'v': ('lips', h_lips(0.1)),
    'th': ('dental', gap_oral(0.05)), 'dh': ('dental', gap_oral(0.05)),
    't': ('alveolar', CONTACT), 'd': ('alveolar', CONTACT), 'n': ('alveolar', CONTACT),
    's': ('alveolar', gap_oral(0.05)), 'z': ('alveolar', gap_oral(0.05)),
    'l': ('alveolar', gap_oral(0.1)),
    'sh': ('postalveolar', gap_oral(0.05)), 'zh': ('postalveolar', gap_oral(0.05)),
    'k': ('velar', CONTACT), 'g': ('velar', CONTACT), 'ng': ('velar', CONTACT),
}
_W = {}


def wall():
    if 'O' not in _W:
        A = GTR.anatomy(GV.REF); O = GTR.outer_wall(A)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(O, axis=0).T))]
        t = np.gradient(O, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.c_[t[:, 1], -t[:, 0]]                       # normal; sign fixed to point down / into the airway
        n = np.where((n[:, 1] < 0)[:, None], n, -n)
        _W.update(A=A, O=O, s=s, n=n)
    return _W


def _at(s0):
    W = wall(); i = int(np.argmin(np.abs(W['s'] - s0)))
    return W['O'][i], W['n'][i]


def target(cons, x):
    """articulator vector (tongue 7, lip h, lip protrusion) for consonant `cons` laid on the context vector x"""
    x = np.array(x, float).copy()
    W = wall(); R = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['R']
    if cons in ('hh',):
        return x
    if cons == 'w':
        return x                                            # caller lays w on the /u/ context and narrows the lips
    place, g = PLACE[cons]
    if place == 'lips':
        x[7] = g; return x
    if place in ('dental', 'alveolar', 'postalveolar'):
        # dental: the front-most wall point (the incisor edge itself is where the lip tube starts: a constriction
        # there would fall between the two tubes)
        s0 = {'dental': S_DENT, 'alveolar': S_ALV, 'postalveolar': S_POST}[place]
        P, n = _at(s0)
        if place == 'postalveolar':                         # blade to the postalveolar wall, tip down behind it
            b = P + n * g; x[3:5] = b
            Pa, na = _at(S_ALV); x[5:7] = Pa + na * 0.5
            x[8] = max(x[8], 0.3)                           # slight lip protrusion (declared)
        else:
            # tip to the place; blade 1 cm behind it, 0.4 cm below the wall (it follows the tip up, never through
            # the palate: moving it with the tip put the /a/ blade through the palate)
            x[5:7] = P + n * g
            Pb, nb = _at(s0 + 1.0); x[3:5] = Pb + nb * (max(g, 0.0) + 0.4)
        return x
    if place == 'velar':
        C = x[0:2]; sel = (W['s'] >= S_VEL[0]) & (W['s'] <= S_VEL[1])
        Os = W['O'][sel]; k = int(np.argmin(np.hypot(*(Os - C).T))); P = Os[k]
        u = (P - C) / np.linalg.norm(P - C)
        Cn = P - u * (R + g)                                # g < 0: the circle reaches 0.1 cm past the wall
        d = Cn - C
        x[0:2] += d; x[3:5] += d; x[5:7] += d; x[2] += 0.5 * d[0]
        return x
    raise KeyError(cons)


def fit_acoustic(name, T, w, starts):
    A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    x, c = GV.fit(A, T, R, mu, Ci, starts, w)
    F, a, seg = GV.formants(A, x, R)
    return x, F


def main():
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if len(sys.argv) > 2 and sys.argv[2] == 'refit': res = {}
    # r: F2 1005, F3 1605 (mid of the singers' IQR); F1 and F4 not constrained
    if 'r' not in res:
        x, F = fit_acoustic('r', np.array([400.0, 1005.0, 1605.0, 3000.0]), np.array([0.0, 1.0, 1.0, 0.0]),
                            [np.array(G[v]['x']) for v in ('o', 'u', 'a')])
        ok = bool(960 <= F[1] <= 1050 and 1500 <= F[2] <= 1710)
        res['r'] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), pass_C1=ok)
        print('r', np.round(F), 'PASS' if ok else 'FAIL', flush=True); json.dump(res, open(OUT, 'w'), indent=1)
    if 'j' not in res:
        Fi = np.array(G['i']['F'], float)
        x, F = fit_acoustic('j', np.array([Fi[0], 1696.0, Fi[2], Fi[3]]), np.array([0.3, 1.0, 0.0, 0.0]),
                            [np.array(G['i']['x']), np.array(G['e']['x'])])
        ok = bool(1575 <= F[1] <= 1817)
        res['j'] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), pass_C2=ok)
        print('j', np.round(F), 'PASS' if ok else 'FAIL', flush=True); json.dump(res, open(OUT, 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'fit':
    main()

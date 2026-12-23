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
import cfg                                        # body.json -> environment, before any switch is read
import os, sys, json
import numpy as np
import g_tract as GTR, g_vowels as GV, g_tongue as GT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'renders', 'g_cons.json')
ORAL, LIPS = GTR.ORAL, GTR.LIPS
gap_oral = lambda a: (a / ORAL[0]) ** (1 / ORAL[1])
h_lips = lambda a: (a / LIPS[0]) ** (1 / LIPS[1])
S_DENT, S_ALV, S_POST, S_VEL = 0.1, 0.6, 1.6, (4.0, 6.5)
# step 2 (fast mode, 2026-11-14): l's open area. A person's l shuts the tip at the ridge and lets the air past the tongue's
# sides; our 1-D tube carries it as one equivalent area. 0.1 cm^2 (Story 2005's lateral) left it closed-sounding (map 01:
# VTL's l is 0.25 open); SPEAKER_LAREA scans it on the atlas. Default 0.1 = as before.
L_AREA = float(os.environ.get('SPEAKER_LAREA', '0.1'))
CONTACT = -0.1
PLACE = {   # consonant -> (place, gap cm or 'lips' h)
    'b': ('lips', 0.0), 'p': ('lips', 0.0), 'm': ('lips', 0.0),
    'f': ('lips', h_lips(0.1)), 'v': ('lips', h_lips(0.1)),
    'th': ('dental', gap_oral(0.05)), 'dh': ('dental', gap_oral(0.05)),
    't': ('alveolar', CONTACT), 'd': ('alveolar', CONTACT), 'n': ('alveolar', CONTACT),
    's': ('alveolar', gap_oral(0.05)), 'z': ('alveolar', gap_oral(0.05)),
    'l': ('alveolar', gap_oral(L_AREA)),
    'sh': ('postalveolar', gap_oral(0.05)), 'zh': ('postalveolar', gap_oral(0.05)),
    'k': ('velar', CONTACT), 'g': ('velar', CONTACT), 'ng': ('velar', CONTACT),
    # d52: an affricate's closure is made where its frication is (the blade at the postalveolar wall: the j / ch of
    # "range" / "church"), so its release opens straight into its own fricative channel (score.AFFRJ)
    'dj': ('postalveolar', CONTACT), 'tj': ('postalveolar', CONTACT), 'nj': ('postalveolar', CONTACT),
}
_W = {}
# R43 (2026-11-10, sound atlas R42): a velar closure is the tongue dorsum against the velum. With /a/-like vowels the shifted body
# circle (R 3.24 cm) lay on the wall from 3.4 to 9.4 cm behind the incisor, i.e. past the junction of velum and posterior
# pharyngeal wall (the velopharyngeal port): the nasal branch was cut off from the voice (ng silent, -44 dB re vowel; men -22) and
# k / g had a 6 cm closure. Published: lingua-velar contact about 5-6 cm from the lip opening (ICPhS 1995 p13.3, MRI + EPG).
# Rule (declared geometry): the body is moved forward in 1 mm steps until its contact ends in front of the port junction, and
# tip / blade are lowered until the contact starts no further forward than VEL_FRONT.
VELAR2 = os.environ.get('SPEAKER_VELAR2', '0') == '1'
VEL_FRONT = 3.5           # cm behind the incisor: the front end allowed for a velar contact (S_VEL[0] - 0.5)


def wall():
    if 'O' not in _W:
        A = GTR.anatomy(GV.REF); O = GTR.outer_wall(A)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(O, axis=0).T))]
        t = np.gradient(O, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.c_[t[:, 1], -t[:, 0]]                       # normal; sign fixed to point down / into the airway
        n = np.where((n[:, 1] < 0)[:, None], n, -n)
        _W.update(A=A, O=O, s=s, n=n)
    return _W


def port_s():
    """arc length (cm behind the incisor) of the velopharyngeal port junction: where the outer wall (velum raised) turns down
    onto the posterior pharyngeal wall (heading below -110 deg for the first time behind the velar region)"""
    W = wall()
    if 'port' not in W:
        t = np.gradient(W['O'], axis=0); ang = np.degrees(np.arctan2(t[:, 1], t[:, 0]))
        k = np.nonzero((W['s'] > S_VEL[1]) & (ang < -60) & (ang > -120))[0]      # heading steeply down
        W['port'] = float(W['s'][k[0]]) if len(k) else 8.0
    return W['port']


def contact_s(x, R):
    """(first, last) arc length of outer-wall points inside the tongue, or None"""
    from polygon import contains_points
    W = wall(); low = 3.0
    I = GTR.inner_wall(x[:7], R, low)
    poly = np.vstack([I, I[-1] + [0.0, -4.0], I[0] + [0.0, -4.0]])
    ins = contains_points(poly, W['O'])
    k = np.nonzero(ins)[0]
    return (float(W['s'][k].min()), float(W['s'][k].max())) if len(k) else None


def _at(s0):
    W = wall(); i = int(np.argmin(np.abs(W['s'] - s0)))
    return W['O'][i], W['n'][i]


VELTIP = os.environ.get('SPEAKER_VELTIP', '0') == '1'
VELTIP_K = float(os.environ.get('SPEAKER_VELTIP_K', '0.0'))
LOCUS = os.environ.get('SPEAKER_LOCUS', '0') == '1'
LLOCUS = float(os.environ.get('SPEAKER_LLOCUS', '0'))
# d65 (SPEAKER_CBODY = s, -1..1; 0 = off): the tongue body under a tip consonant, the hard / soft axis (user 2026-12-01: the
# consonant's "composition"; Russian's hard / soft series differ only here: hard = the body raised and backed toward the
# soft palate, soft = raised and fronted toward the hard palate, at a similar height; Padgett et al. 2024, ultrasound).
# s > 0 moves the body forward by s x (the /i/ body - the /u/ body) (soft), s < 0 back (hard); the tip is laid after.
CBODY = float(os.environ.get('SPEAKER_CBODY', '0'))
CBODY_SET = ('t', 'd', 'n', 'l', 's', 'z', 'th', 'dh')
# d65 (SPEAKER_ALVPLACE, cm along the palate from the incisor edge; 0 = S_ALV): where t d n l meet the roof of the mouth. On
# this wall 0.6 cm (S_ALV) is the back of the upper incisors (the wall dips there, y 6.90 -> 6.79 at 1.0 cm); the ridge
# itself is at 1.2-1.5 cm (y 6.86). With the tip at 0.6 the d's F3 fell 120-220 Hz into the closure from every vowel
# (a curled-back tip's signature, d64: ours -68..-113 Hz into t d n, English speakers / singers +5..+26); the ridge
# (1.4-1.5) gives +13 at any tract length (d65), the vowels' F2 kept. s / z stay at S_ALV (their jet needs the teeth).
ALVPLACE = float(os.environ.get('SPEAKER_ALVPLACE', '0'))
ALV_SET = ('t', 'd', 'n', 'l')
LCODA = os.environ.get('SPEAKER_LCODA', '0') == '1'
# wd2 (SPEAKER_LABJAW = k, 0..1; 0 = off): the jaw rises to close the lips (Keating, Lindblom, Lubker & Kreiman 1994, from memory), so the
# tongue it carries leaves the open vowel's place during m b p: k of the way to the neutral vowel. Ours kept the vowel's open jaw and only shut the lips.
LABJAW = float(os.environ.get('SPEAKER_LABJAW', '0'))
# d48 (SPEAKER_LDGEOM = cm, 0 off): the labiodental's own geometry. In f / v the lower lip is drawn back under the upper
# incisors (VTL JD3 "ll-dental-fricative": lip protrusion -0.36 / -0.17, jaw retracted; the lip opening 0.16-0.31 cm in
# front of the incisors, the 0.15 cm^2 constriction ~0.5 cm long at the opening; Birkholz 2014). Our f narrowed the
# whole 1.47 cm lip tube in front of the incisors to 0.1 cm^2: a long narrow channel ringing near 10 kHz (f centroid 10.4
# kHz vs the singers' 6.7, VTL's 5.1; runs/d48). The f / v target now also retracts the lips so that the lip tube (the
# constriction in front of the incisor edge) is LDGEOM cm long; the gesture's envelope carries it like every target.
LDGEOM = float(os.environ.get('SPEAKER_LDGEOM', '0'))
LOCUS_GROUP = dict(th='dental', dh='dental', t='alveolar_stop', d='alveolar_stop', n='alveolar_nasal', s='alveolar_fric',
                   z='alveolar_fric')
# D21: l is left out (its onset was already within 86 Hz of the men's; with the locus body the user heard it swallowed)
_DB = {}


def _locus_body():
    if 'v' not in _DB:
        try: _DB['v'] = json.load(open(OUT)).get('locus_body') or {}
        except Exception: _DB['v'] = {}
        # d68 (SPEAKER_LOCUSW, json {group: weight}): the coronal groups' pull toward their locus body, fitted to the real
        # men's F2 transitions from the acoustic landmark (d67), replacing D18's onset-only fit
        ow = os.environ.get('SPEAKER_LOCUSW', '')
        if ow:
            _DB['v'] = {k: dict(v) for k, v in _DB['v'].items()}
            for k, w in json.loads(ow).items():
                if k in _DB['v']: _DB['v'][k]['weight'] = float(w)
    return _DB['v']


_LB = {}
DORSAL_GUARD = os.environ.get('SPEAKER_DGUARD', '0') == '1'
_GA = {}


def _dorsal_min(x):
    """narrowest area (cm^2) of the tract between 2 cm above the glottis and 2.5 cm behind the incisors (the dorsal region)"""
    if 'A' not in _GA:
        _GA['A'] = GTR.anatomy(GV.REF); _GA['R'] = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['R']
    a, seg = GTR.area_function(_GA['A'], np.asarray(x[:7], float), _GA['R'], x[7], x[8])
    s_ = np.r_[0, np.cumsum(seg)]; L = s_[-1]; c = 0.5 * (s_[:-1] + s_[1:])
    b = np.asarray(a)[(c < L - 2.5) & (c > 2.0)]
    return float(b.min()) if len(b) else 9.0




def _lbodies():
    if 'v' not in _LB:
        try: _LB['v'] = json.load(open(OUT))
        except Exception: _LB['v'] = {}
    return _LB['v']


def _target_nolocus(cons, x):
    global LLOCUS
    k = LLOCUS; LLOCUS = 0.0
    try: return target(cons, x)
    finally: LLOCUS = k


def _lip_th():
    import score as SC
    return SC.body_kw().get('lip_th', 1.47)


def target(cons, x):
    """articulator vector (tongue 7, lip h, lip protrusion) for consonant `cons` laid on the context vector x"""
    x = np.array(x, float).copy()
    if cons == 'lx':     # D27: the dark (coda) l: the tongue body to the fitted velarized body, then the l's tip
        # d37 (SPEAKER_LCODA=1): the coda body fitted to the sung coda l (F2 1219, men; the spoken-fitted l_dark gave 835)
        lc = _lbodies().get('l_coda') if LCODA else None
        x[0:3] = lc['body'] if lc is not None else json.load(open(OUT))['l_dark']['body']; cons = 'l'
        if lc is not None:
            return _target_nolocus(cons, x)
    W = wall(); R = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['R']
    if cons in ('hh',):
        return x
    if cons == 'w':
        return x                                            # caller lays w on the /u/ context and narrows the lips
    place, g = PLACE[cons]
    if place == 'lips':
        x[7] = g
        if LABJAW > 0 and cons in ('m', 'b', 'p'):
            import score as _SC
            x[0:7] = x[0:7] + LABJAW * (np.array(_SC.targets()['ax'][0:7], float) - x[0:7])
        if LDGEOM > 0 and cons in ('f', 'v'):
            x[8] = LDGEOM - _lip_th()                       # lip tube = LDGEOM cm (x[8] is added to the lip thickness)
        return x
    if LLOCUS > 0 and cons == 'l':
        # d37 (SPEAKER_LLOCUS = w): the lateral's own tongue body. To let air past the tongue's sides the l narrows and
        # retracts the body (a dorsal gesture beside the tip's; Sproat & Fujimura 1993), so its F2 hardly follows the
        # vowel: library men sung, l-onset F2 = 0.10 F2_vowel + 1249 Hz (n 400; d37_l.py), ours 0.93 F2_v + 17 (the
        # body was the vowel's). The body moves to the fitted lateral body (D18) by w = 1 - the sung slope.
        # body fitted to the sung l's formants with the posture prior and an open tract (d37_lfit.py: F 366 / 1357 / 2498
        # vs the men's 394 / 1372 / 2580); the D18 lateral body shut the tract (the l fell 60-80 dB)
        lb = _lbodies().get('l_body')
        if lb is not None: x[0:3] = x[0:3] + LLOCUS * (np.array(lb['body']) - x[0:3])
    if LOCUS and cons in LOCUS_GROUP:
        # D18 (runs/d18): a coronal's tongue body moves toward its group's locus body by 1 - the men's locus slope
        D = _locus_body().get(LOCUS_GROUP[cons])
        if D is not None:
            x0b = x[0:3].copy(); wgt = D['weight']
            x[0:3] = x0b + wgt * (np.array(D['body']) - x0b)
            if DORSAL_GUARD:
                # d37 (SPEAKER_DGUARD): the locus body was fitted to the onset F2 only, and in close / rounded contexts it
                # raised the dorsum into a second channel as narrow as the s's own (s before i 0.072 cm^2 behind, the
                # vowel's 0.149; d37): after the s the open glottis' flow hissed there, a k ("fleece was" -> "squad",
                # "swans" -> "scum", "wine" -> "climb"). A coronal moves the tip and blade; its body may front / back
                # but not narrow the tract behind its place below the context vowel's: the weight shrinks until it holds.
                lim = _dorsal_min(np.r_[x0b, x[3:]]) * 0.95
                if _dorsal_min(x) < lim:
                    lo_, hi_ = 0.0, wgt
                    for _ in range(8):
                        m_ = 0.5 * (lo_ + hi_); x[0:3] = x0b + m_ * (np.array(D['body']) - x0b)
                        if _dorsal_min(x) < lim: hi_ = m_
                        else: lo_ = m_
                    x[0:3] = x0b + lo_ * (np.array(D['body']) - x0b)
    if CBODY != 0.0 and cons in CBODY_SET:
        import score as _SC
        Tv = _SC.targets()                                  # the axis: the /i/ body minus the /u/ body (front vs back)
        dv = np.array(Tv['ii'][0:3], float) - np.array(Tv['uu'][0:3], float); x0b = x[0:3].copy()
        x[0:3] = x0b + CBODY * dv
        # guard: the body may move but not make a second channel behind the place narrower than the context's (or 0.3 cm^2):
        # at s = 1 the soft l shut against the palate (0.00 cm^2)
        lim = min(_dorsal_min(np.r_[x0b, x[3:]]), 0.3)
        if _dorsal_min(x) < lim:
            lo_, hi_ = 0.0, 1.0
            for _ in range(8):
                m_ = 0.5 * (lo_ + hi_); x[0:3] = x0b + m_ * CBODY * dv
                if _dorsal_min(x) < lim: hi_ = m_
                else: lo_ = m_
            x[0:3] = x0b + lo_ * CBODY * dv
    if place in ('dental', 'alveolar', 'postalveolar'):
        # dental: the front-most wall point (the incisor edge itself is where the lip tube starts: a constriction
        # there would fall between the two tubes)
        s0 = {'dental': S_DENT, 'alveolar': S_ALV, 'postalveolar': S_POST}[place]
        if place == 'alveolar' and ALVPLACE > 0 and cons in ALV_SET: s0 = ALVPLACE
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
        x0 = x.copy()

        def lay(fwd):
            y = x0.copy(); y[0] += fwd
            C = y[0:2]; sel = (W['s'] >= S_VEL[0]) & (W['s'] <= S_VEL[1])
            Os = W['O'][sel]; k = int(np.argmin(np.hypot(*(Os - C).T))); P = Os[k]
            u = (P - C) / np.linalg.norm(P - C)
            Cn = P - u * (R + g)                            # g < 0: the circle reaches 0.1 cm past the wall
            d = Cn - C
            y[0:2] += d
            if VELTIP:
                # D24 (runs/d24): a velar raises the dorsum; the blade and tip stay where the vowel holds them (people's
                # tip rests behind the lower incisors in k / g). Carrying them up with the body (the rigid translation
                # before) brought the blade within 0.03-0.14 cm² of the palate in front of the closure: at the release
                # the air ran through that channel and hissed at 4-11 kHz ("cold" heard "tsold")
                y[3:5] += VELTIP_K * d; y[5:7] += VELTIP_K * d
            else:
                y[3:5] += d; y[5:7] += d
            y[2] += (0.5 * d[0]) if not VELAR2 else max(0.0, 0.5 * d[0] + 0.5 * fwd)   # R43: the root never moves back
            return y
        if not VELAR2:
            return lay(0.0)
        sp = port_s()

        def open_behind(yy):
            """the airway from the glottis to the port stays open (>= 0.15 cm²): a velar must not pinch the pharynx"""
            a, sg = GTR.area_function(W['A'], yy[:7], R, yy[7], yy[8], sing=True)
            fr = np.cumsum(sg) / sg.sum()
            return a[(fr > 0.15) & (fr < 0.56)].min() >= 0.15        # 0.55 = the network's velum branch
        ok = lambda c: c is not None and c[1] <= sp and c[0] >= VEL_FRONT
        y = lay(0.0)
        for fwd in sorted(np.round(np.arange(-2.0, 2.01, 0.1), 2), key=abs):     # smallest move that keeps it velar
            yy = lay(fwd); c = contact_s(yy, R)
            if c is not None and c[1] <= sp and open_behind(yy):
                y = yy
                if ok(c): break
        for drop in np.arange(0.0, 1.51, 0.1):          # tip / blade down until the contact starts behind VEL_FRONT
            z = y.copy(); z[4] -= drop; z[6] -= drop; c = contact_s(z, R)
            if c is None or c[0] >= VEL_FRONT: break
        return z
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

"""S3 vocal tract model, first tier: vowel substrate from MRI plus the singer's lower-tract adjustment.

1. Vowel substrate (Story & Titze 1998; Story 2005, tier I), rebuilt from the published data rather than the
   paper's tables. Two MRI sessions of the same adult male, 44 sections each: Story, Titze & Hoffman 1996
   (10 vowels, 0.396825 cm sections) and Story 2008, JASA 123:327 (11 vowels imaged in 2002, per-vowel
   section length; values as transcribed in the Zanartu/Alzamendi TBCM code, getMaleVocalTract_Story2008.m,
   spot-checked against the paper's Table I). Story 2008 notes that repeated sessions sample the speaker's
   range of shapes for a vowel; the 21 shapes are converted to equivalent diameters on the 44-section grid
   and a principal-component analysis gives the mean diameter function and the two leading modes:
       D(x) = D_mean(x) + q1 phi1(x) + q2 phi2(x),  A(x) = pi/4 D(x)^2.
   The exact vowels are the 2002 shapes. Why: the 1996 /i/ has a 0.094 cm^2 palatal constriction (2002:
   0.35 cm^2); at a sung flow of ~250 cm^3/s that is a near-fricative channel (kinetic drop ~2-3 cmH2O),
   which halved the glottal flow and made /i/ 20 dB weaker than /a/ in the coupled model, while ten
   VocalSet male singers (straight scales, F0 140-200 Hz) sing /i/ within 1 dB of /a/ (median -0.7 dB).
   The 2002 formants match the same singers as well as the 1996 ones (/i/ 310/1863 vs 308/1902 Hz; the
   sung "e" matches the 2002 /e/, 466/1564 vs 488/1609 Hz).
2. Singer's lower vocal tract (Mainka et al. 2015, PLOS ONE 10:e0132241; 13 male classical singers, MRI,
   singing vs speech-like phonation of the same vowels): larynx lowered 8 mm on average, hypopharyngeal
   cross-section +21.9 %, epilaryngeal portion not significantly changed.
   Applied as: the hypopharyngeal segment (from the epilarynx outlet to HYPO_TOP above the glottis) is
   lengthened by the larynx drop and its area scaled by (1 + widening); the epilarynx is left as it is.
   The segment limits are ours, read from the /a/ area function: the epilarynx tube is the narrow
   (< 0.6 cm^2) first ~3.2 cm, and the hypopharynx is taken as the next 2 cm.
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DX = 0.396825                                                          # 1996 section length (cm)
VOWELS96 = ['ii', 'ih', 'eh', 'ae', 'ah', 'aa', 'aw', 'uh', 'oo', 'uu']
VOWELS = ['ii', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'aw', 'oo', 'uh', 'uu']  # 2002: i I e E ae V A O o U u
_A96 = np.load(os.path.join(HERE, 'out', 'story96_vowels.npy'))       # (10, 44), order of VOWELS96
_A = np.load(os.path.join(HERE, 'out', 'story08_vowels.npy'))          # (11, 44), order of VOWELS
VOWEL_DX = dict(zip(VOWELS, np.load(os.path.join(HERE, 'out', 'story08_dx.npy'))))
_D = np.sqrt(4 * _A / np.pi)
_DALL = np.vstack([_D, np.sqrt(4 * _A96 / np.pi)])
D_MEAN = _DALL.mean(0)
_U, _S, _Vt = np.linalg.svd(_DALL - D_MEAN, full_matrices=False)
PHI = _Vt[:2]                                                          # unit-norm mode shapes
VAR_EXPLAINED = (_S ** 2 / np.sum(_S ** 2))[:4]
Q = (_D - D_MEAN) @ PHI.T                                              # (11, 2) vowel coefficients
VOWEL_Q = {v: Q[i] for i, v in enumerate(VOWELS)}
RESID = {v: _D[i] - D_MEAN - Q[i] @ PHI for i, v in enumerate(VOWELS)}  # what two modes do not capture

EPI_TOP = 3.2      # cm, top of the epilarynx tube (from the /a/ area function)
HYPO_TOP = 5.2     # cm


def area(q1, q2, exact_vowel=None):
    """area function (cm^2) on the 44 MRI sections. exact_vowel adds back the measured residual."""
    d = D_MEAN + q1 * PHI[0] + q2 * PHI[1]
    if exact_vowel is not None:
        d = d + RESID[exact_vowel]
    return np.pi / 4 * np.maximum(d, 0.05) ** 2


# Which session's shape is used for each sung vowel: the one whose formants (this tract model, singer's
# lower tract) are closer to ten VocalSet male singers (Praat Burg, F0 100-165 Hz; F1/F2 medians
# a 650/1060, e 488/1609, i 308/1902, o 512/822, u 383/915 Hz; log-distance over F1 and F2):
#   aa: 1996 633/1063 vs 2002 595/926 -> 1996;  ii: 293/1868 vs 310/1863 -> 2002 (and see above);
#   e : 1996 /E/ 568/1340, 2002 /e/ 466/1564 -> 2002 'ey';  oo: 444/902 vs 501/756 -> 2002;
#   uu: 301/950 vs 326/786 -> 2002.  Other vowels: 2002 (not yet compared).
SESSION = {'aa': 1996}
_D96 = dict(zip(VOWELS96, np.sqrt(4 * _A96 / np.pi)))


def vowel(name, exact=True):
    """area function (44 sections) of a measured vowel; length per section in VOWEL_DX / DX"""
    if exact and SESSION.get(name) == 1996:
        return np.pi / 4 * _D96[name] ** 2
    q = VOWEL_Q[name]
    return area(q[0], q[1], name if exact else None)


def section_length(name):
    return DX if SESSION.get(name) == 1996 else VOWEL_DX[name]


def singer(A, larynx_drop=0.8, hypo_widen=0.219, dx=DX):
    """lower the larynx by stretching the hypopharyngeal segment and widen it (Mainka et al. 2015).
    Returns (areas on a uniform grid of the original section count, new length in cm)."""
    n = len(A); x = (np.arange(n) + 0.5) * dx; L = n * dx
    seg = (x >= EPI_TOP) & (x < HYPO_TOP)
    A2 = A.copy(); A2[seg] *= (1 + hypo_widen)
    # coordinate stretch inside the segment
    xe = np.where(x < EPI_TOP, x, np.where(x < HYPO_TOP, EPI_TOP + (x - EPI_TOP) * (1 + larynx_drop / (HYPO_TOP - EPI_TOP)),
                                           x + larynx_drop))
    L2 = L + larynx_drop
    xg = (np.arange(n) + 0.5) * L2 / n
    return np.interp(xg, xe, A2), L2


def sung(name, **kw):
    """the measured (2002) vowel with the singer's lower tract: (areas, length in cm)"""
    return singer(vowel(name), dx=section_length(name), **kw)

"""S3 vocal tract model, first tier: vowel substrate from MRI plus the singer's lower-tract adjustment.

1. Vowel substrate (Story & Titze 1998; Story 2005, tier I), rebuilt from the published data rather than the
   paper's tables. The ten MRI area functions of one adult male (Story, Titze & Hoffman 1996; 44 sections
   of 0.396825 cm) are converted to equivalent diameters, and a principal-component analysis gives the mean
   diameter function and the two leading modes:
       D(x) = D_mean(x) + q1 phi1(x) + q2 phi2(x),  A(x) = pi/4 D(x)^2.
   Every vowel is a point (q1, q2); the measured vowels are their own projections.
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
DX = 0.396825
VOWELS = ['ii', 'ih', 'eh', 'ae', 'ah', 'aa', 'aw', 'uh', 'oo', 'uu']
_A = np.load(os.path.join(HERE, 'out', 'story96_vowels.npy'))          # (10, 44), order of VOWELS
_D = np.sqrt(4 * _A / np.pi)
D_MEAN = _D.mean(0)
_U, _S, _Vt = np.linalg.svd(_D - D_MEAN, full_matrices=False)
PHI = _Vt[:2]                                                          # unit-norm mode shapes
VAR_EXPLAINED = (_S ** 2 / np.sum(_S ** 2))[:4]
Q = (_D - D_MEAN) @ PHI.T                                              # (10, 2) vowel coefficients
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


def vowel(name, exact=True):
    q = VOWEL_Q[name]
    return area(q[0], q[1], name if exact else None)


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

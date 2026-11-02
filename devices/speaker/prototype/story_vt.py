"""Stage B(a): Story (2005) parametric area-function model ("A parametric model of the vocal tract area function for
vowel and consonant simulation", JASA 117:3231; read 2026-11-02, Arizona SAPL reprint). Implemented from the paper.

Tier I  (eq. 3)  V(i) = pi/4 [Omega(i) + q1 phi1(i) + q2 phi2(i)]^2, i = 1..44 (1 just above the glottis, 44 at the
                 lips), tubelet length D = 0.396825 cm (17.46 cm). Omega, phi1, phi2: Appendix A Table III (one male
                 speaker's MRI vowels, Story et al. 1996, normalised to the mean length, principal components).
Tier II (eqs. 5-9) C(i) = 1 - m_c d_c exp(-ln16 [(i - l_c)/r_cb]^2) for i < l_c, r_cf for i > l_c;
                 d_c = 1 - a_c / V(l_c); r_cf = s_c r_c / (1 + s_c), r_cb = r_c / (1 + s_c); C = max(C, 0);
                 A(i) = V(i) prod_k C_k(i).
Tier III (eqs. 11-13) section lengths L(i) = D a(i) b(i), a = 1 + p_g g_g(i), b = 1 + p_m g_m(i), with
                 g(i) = exp(-K [(i - l)/(2 r)]^2) / sum_i exp(...), K = 2 ln(10000); p_g < 0 lowers the larynx
                 (cm), p_m > 0 protrudes the lips (cm); l_g = 1, l_m = 44.
Tier IV  nasal port area a_np (first nasal section); nasal consonants a_np > 0.
Transitions (eq. 14): minimum jerk u0 + (uf - u0)(10 s^3 - 15 s^4 + 6 s^5).
Tables I / II: consonant parameters (q1, q2 of the consonant's own vowel context in the paper's demos; l_c, a_c,
r_c, s_c, m_c, a_np). Row identities by place (section index): 44 bilabial, 39 alveolar, 30 velar (stops); 44 / 38 /
31 nasals m / n / ng; fricatives 43 / 42 / 41 / 36 = labiodental / dental / alveolar / postalveolar (assigned from
the locations; the PDF's symbol font did not survive extraction); liquids: two constrictions, rhotic [12, 35] and
lateral [12, 40] (Table II, "best fit" rows; the "formant-tuned" rows are kept as alternatives).
"""
import numpy as np

N = 44
D = 0.396825
OMEGA = np.array([0.636, 0.561, 0.561, 0.550, 0.598, 0.895, 1.187, 1.417, 1.380, 1.273, 1.340, 1.399, 1.433, 1.506,
                  1.493, 1.473, 1.499, 1.529, 1.567, 1.601, 1.591, 1.547, 1.570, 1.546, 1.532, 1.496, 1.429, 1.425,
                  1.496, 1.608, 1.668, 1.757, 1.842, 1.983, 2.073, 2.123, 2.194, 2.175, 2.009, 1.785, 1.675, 1.539,
                  1.405, 1.312])
PHI1 = np.array([0.018, 0.001, -0.013, -0.025, -0.036, -0.048, -0.062, -0.076, -0.093, -0.111, -0.130, -0.149, -0.167,
                 -0.183, -0.196, -0.204, -0.207, -0.203, -0.193, -0.175, -0.151, -0.119, -0.082, -0.041, 0.004, 0.051,
                 0.097, 0.141, 0.181, 0.214, 0.240, 0.257, 0.264, 0.260, 0.246, 0.224, 0.194, 0.159, 0.122, 0.087,
                 0.057, 0.038, 0.034, 0.048])
PHI2 = np.array([-0.013, -0.007, -0.029, -0.059, -0.088, -0.108, -0.120, -0.123, -0.118, -0.107, -0.092, -0.075,
                 -0.056, -0.035, -0.014, 0.008, 0.032, 0.057, 0.084, 0.111, 0.138, 0.164, 0.188, 0.206, 0.218, 0.221,
                 0.214, 0.195, 0.164, 0.121, 0.070, 0.013, -0.046, -0.100, -0.143, -0.167, -0.165, -0.132, -0.066,
                 0.031, 0.148, 0.264, 0.346, 0.338])
# Table IV vowel coefficients, in the paper's order (symbols lost in extraction; identified by formants in sb_story_check)
TABLE_IV = [(-5.176, -2.556), (-1.092, 0.677), (2.561, 3.849), (3.471, 1.729), (0.102, -3.565), (0.981, 1.043),
            (0.331, 2.315), (0.128, 1.356), (-0.493, -1.910), (-2.685, -2.065)]
# Table I (q1, q2, l_c, a_c, r_c, s_c, m_c, a_np)
CONS = {
    'b': (-1.5, 0.5, 44, 0.0, 4, 1.0, 1.1, 0.0), 'd': (-1.5, 2.0, 39, 0.0, 6, 1.1, 1.3, 0.0),
    'g': (0.0, 0.0, 30, 0.0, 10, 1.5, 1.2, 0.0),
    'm': (0.0, -3.0, 44, 0.0, 4, 1.0, 1.1, 1.04), 'n': (-0.5, 0.4, 38, 0.0, 11, 3.0, 1.3, 1.09),
    'ng': (3.0, -1.0, 31, 0.0, 8, 1.5, 2.0, 1.26),
    'f': (-3.0, -2.0, 43, 0.1, 4, 1.0, 1.0, 0.0), 'th': (1.0, 2.0, 42, 0.05, 9, 0.3, 1.0, 0.0),
    's': (0.5, 3.5, 41, 0.05, 9, 0.6, 1.0, 0.0), 'sh': (-4.0, 3.5, 36, 0.05, 11, 0.4, 1.0, 0.0),
}
# Table II liquids: (q1, q2, [l_c], [a_c], [r_c], [s_c], [m_c]) - "best fit" rows
LIQ = {'r': (0.0, 2.0, (12, 35), (1.0, 0.6), (4, 4), (1, 1), (1, 1)),
       'l': (3.0, 0.0, (12, 40), (3.5, 1.0), (4, 4), (1, 1), (1, 1))}
LIQ_TUNED = {'r': (0.0, -1.0, (12, 32), (0.4, 0.1), (4, 6), (1, 1), (1, 1)),
             'l': (2.0, -2.0, (12, 40), (3.0, 0.1), (4, 4), (1, 1), (1, 1))}


A_MIN_VOWEL = 0.05   # cm^2: the vowel tier never closes the tract (closures come from tier II)


def vowel(q1, q2):
    d = OMEGA + q1 * PHI1 + q2 * PHI2
    return np.maximum(np.pi / 4 * np.maximum(d, 0.0) ** 2, A_MIN_VOWEL)


def constriction(V, lc, ac, rc, sc=1.0, mc=1.0):
    """Story eq. 5-9 on 1-based section index lc (may be fractional)"""
    i = np.arange(1, N + 1, dtype=float)
    Vl = np.interp(lc, i, V)
    dc = 1.0 - ac / max(Vl, 1e-9)
    rcf = sc * rc / (1 + sc); rcb = rc / (1 + sc)
    r = np.where(i < lc, rcb, rcf)
    C = 1.0 - mc * dc * np.exp(-np.log(16) * ((i - lc) / r) ** 2)
    return np.maximum(C, 0.0)


def lengths(pg=0.0, rg=8.0, pm=0.0, rm=8.0, lg=1.0, lm=float(N)):
    """Story eq. 11-13: per-section lengths (cm)"""
    i = np.arange(1, N + 1, dtype=float); K = 2 * np.log(10000.0)
    gg = np.exp(-K * ((i - lg) / (2 * rg)) ** 2); gg /= gg.sum()
    gm = np.exp(-K * ((i - lm) / (2 * rm)) ** 2); gm /= gm.sum()
    # p_g, p_m are in cm (Story): each adds its length, spread over its region by the normalised weights g. Read as
    # D (1 + p g / sum g), eq. 11-12 would change the length by only D * p (fixed 2026-11-02)
    return D + pg * gg + pm * gm


def area_function(q1, q2, cons=(), pg=0.0, pm=0.0):
    """returns (areas per section, section lengths); cons: iterable of (lc, ac, rc, sc, mc)"""
    V = vowel(q1, q2); A = V.copy()
    for c in cons:
        A = A * constriction(V, *c)
    return A, lengths(pg=pg, pm=pm)


def to_uniform(A, L, n=44):
    """resample non-uniform sections onto n equal sections over the same total length (for phys_tract)"""
    edges = np.concatenate([[0.0], np.cumsum(L)]); centres = 0.5 * (edges[:-1] + edges[1:])
    tot = edges[-1]; x = (np.arange(n) + 0.5) * tot / n
    return np.interp(x, centres, A), float(tot)


def minjerk(s):
    s = np.clip(s, 0.0, 1.0); return 10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5

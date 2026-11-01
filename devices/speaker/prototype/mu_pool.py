"""Neural sources of fluctuation: motor-unit pools for the laryngeal muscles.

The idea is Titze (1991, JSHR 34:460, "A model for neurologic sources of aperiodicity in vocal fold
vibration"): ~100 motor units per muscle with random phases and randomised firing rates. Their summed
twitches ripple the muscle tension, so F0 and amplitude perturb. The ripple shrinks with more units and
higher firing rates and grows with variable unit size and firing. Manríquez et al. (2019, IEEE TNSRE)
put the same idea, in Fuglevand's (1993) pool form, into the activation of body-cover vocal fold models.

Pool structure: Fuglevand, Winter & Patla (1993, J Neurophysiol 70:2470), nominal parameters:
  n units, exponential recruitment thresholds RTE_i = exp(ln(RR) i / n), RR = 30;
  twitch f(t) = P t/T exp(1 - t/T), peak range RP = 100 (P_i = exp(ln(RP) i / n));
  contraction-time range RCT = 3, the weakest unit slowest;
  firing FR_i = g (E - RTE_i) + MFR above threshold, g = 1, capped at the unit's peak rate;
  peak rates PFR_1 - PFRD * RTE_i / RTE_n, with PFR_1 35 Hz and PFRD 10 Hz;
  inter-spike interval Gaussian, CV 0.2.
Laryngeal values replace the limb ones where they are measured:
  n = 100 per muscle (Titze 1991, "approximately 100");
  longest contraction time: TA 32 ms (canine vocalis twitch 22-32 ms, Alipour-Haghighi, Titze & Durham
  1987); LCA 32 ms (canine LCA 29 +- 1.6 ms; PCA 32, IA 32; Hunter-style excised data, PMC1552101);
  CT 93 ms, scaled from TA by the in-vivo posture response times CT 100.8 / TA 34.5 ms
  (Vahabzadeh-Hagh et al. 2019);
  firing rates: laryngeal single units during phonation fire at ~24 spikes/s typically, ~30 at maximal
  phonation, and start near ~6/s at recruitment (Luschei, Ramig, Baker & Smith 1999, J Neurophysiol
  81:2131). So MFR 8 Hz (Fuglevand's value, close to the ~6/s onset), PFR_1 30 Hz, PFRD 5 Hz.
  (An earlier version used 30-60 Hz from breathing-related unit spectra; corrected to the phonation data.)
Not modelled: the force-rate saturation (fusion) gain of Fuglevand; synchronisation; common drive.

Output: activation a(t) = a_target(t) * F(t) / <F>, where F is the summed twitch force of the pool at
the excitation whose mean force gives a_target. The mean follows the control and the ripple is the
pool's.
"""
import numpy as np

POOL = dict(n=100, RR=30.0, RP=100.0, RCT=3.0, g=1.0, MFR=8.0, PFR1=30.0, PFRD=5.0, cv=0.2)
TL = dict(CT=0.093, TA=0.032, LCA=0.032)


class Pool:
    def __init__(self, muscle, seed=0, p=POOL):
        self.p = p; n = p['n']; i = np.arange(1, n + 1)
        self.rte = np.exp(np.log(p['RR']) * i / n)
        self.P = np.exp(np.log(p['RP']) * i / n)
        c = np.log(p['RP']) / np.log(p['RCT'])
        self.T = TL[muscle] * (1.0 / self.P) ** (1.0 / c)                 # longest for the weakest unit
        self.pfr = p['PFR1'] - p['PFRD'] * self.rte / self.rte[-1]
        self.rng = np.random.default_rng(seed)
        self.Emax = self.rte[-1] + (self.pfr[-1] - p['MFR']) / p['g']       # last unit reaches its peak
        E = np.linspace(0, self.Emax, 2000)
        self.E_tab = E; self.F_tab = np.array([self.mean_force(e) for e in E]); self.Fmax = self.F_tab[-1]

    def rates(self, E):
        fr = self.p['g'] * (E - self.rte) + self.p['MFR']
        fr = np.minimum(fr, self.pfr)
        return np.where(E >= self.rte, fr, 0.0)

    def mean_force(self, E):
        return float(np.sum(self.P * self.T * np.e * self.rates(E)))      # twitch area = P T e

    def excitation(self, a):
        return np.interp(np.clip(a, 0, 1) * self.Fmax, self.F_tab, self.E_tab)

    def activation(self, a_target, fs):
        """a_target: array at rate fs (control rate). Returns fluctuating activation, same length."""
        a_target = np.asarray(a_target, float)
        lead = int(0.5 * fs)                                                # settle the pool first
        a_target = np.concatenate([np.full(lead, a_target[0]), a_target]); N = len(a_target)
        E = self.excitation(a_target)
        F = np.zeros(N); Fm = np.zeros(N)
        L = int(8 * TL['CT'] * fs) + 1; tt = np.arange(L) / fs
        for k in range(self.p['n']):
            fr = self.p['g'] * (E - self.rte[k]) + self.p['MFR']
            fr = np.where(E >= self.rte[k], np.minimum(fr, self.pfr[k]), 0.0)
            if fr.max() <= 0:
                continue
            spikes = np.zeros(N)
            t = self.rng.uniform(0, 1.0 / max(fr.max(), 1.0))              # random phase
            while t < N / fs:
                j = int(t * fs)
                r = fr[j]
                if r <= 0:
                    t += 0.005; continue
                spikes[j] += 1.0
                t += max(1e-3, self.rng.normal(1.0 / r, self.p['cv'] / r))
            tw = self.P[k] * tt / self.T[k] * np.exp(1 - tt / self.T[k])
            F += np.convolve(spikes, tw)[:N]
            Fm += self.P[k] * self.T[k] * np.e * fr
        Fm = np.maximum(Fm, 1e-12)
        ratio = np.where(Fm > 1e-9, F / Fm, 1.0)
        return (a_target * ratio)[lead:]


def activations(targets, fs, seed=0):
    """targets: dict muscle -> array. Returns dict muscle -> fluctuating activation."""
    return {m: Pool(m, seed + i).activation(v, fs) for i, (m, v) in enumerate(targets.items())}

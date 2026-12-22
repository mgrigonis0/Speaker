// Speaker: the body's physics per sample, in C++ (2026-12-02, prototype 1: the live preview).
// A line-for-line port of prototype/v2.py `run` (the numba kernel), restricted to the configuration the default body
// runs (body.json as of 12-02): the geometric folds (V2_GLOTTIS=geo, fp[28]) with flutter, jitter and the onset
// envelope; the jet and wall noise sources with the Strouhal corner (V2_SRC) and its second pole (V2_OPOLE); the
// glottal jet noise (V2_GJET) as a wall source with three poles and the Reynolds gate; the boundary layer, heat
// conduction, yielding walls, wall radiation; the piriform branch rule. Anything else is refused by check(): the port
// covers what is verified against the Python (tools/core/), nothing more.
// What it leaves out on purpose (no effect on the output with the geometric folds, see the note at Step::folds):
// the two-mass mechanics (x1, x2, the body mass) integrate in the Python but feed nothing back when fp[28] > 0.
// Header-only C++17, no Max, no allocation inside step() (CONVENTIONS: the audio thread never allocates).
#pragma once
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>

namespace spk {

constexpr double kPi = 3.14159265358979323846;   // never PI: Max's z_dsp.h defines it (CONVENTIONS)
constexpr double RHO = 0.00114, C = 35000.0, MU = 1.86e-4;   // cgs (v2.py)
constexpr double FS = 176400.0, DT = 1.0 / 176400.0;
constexpr double GATE_TAU = 0.003, SRC_LAB = 6000.0;

// numpy / numba legacy Gaussian: MT19937 (init_genrand) + the polar method with a cached second value, so the
// jitter's draws are the Python's own (np.random.seed(7) inside the kernel)
struct LegacyGauss {
    uint32_t mt[624]; int mti = 625; bool has = false; double cached = 0.0;
    void seed(uint32_t s) {
        mt[0] = s;
        for (mti = 1; mti < 624; mti++) mt[mti] = 1812433253u * (mt[mti - 1] ^ (mt[mti - 1] >> 30)) + (uint32_t)mti;
        has = false;
    }
    uint32_t next32() {
        static const uint32_t mag01[2] = {0x0u, 0x9908b0dfu};
        uint32_t y;
        if (mti >= 624) {
            int kk;
            for (kk = 0; kk < 624 - 397; kk++) {
                y = (mt[kk] & 0x80000000u) | (mt[kk + 1] & 0x7fffffffu);
                mt[kk] = mt[kk + 397] ^ (y >> 1) ^ mag01[y & 0x1u];
            }
            for (; kk < 623; kk++) {
                y = (mt[kk] & 0x80000000u) | (mt[kk + 1] & 0x7fffffffu);
                mt[kk] = mt[kk + (397 - 624)] ^ (y >> 1) ^ mag01[y & 0x1u];
            }
            y = (mt[623] & 0x80000000u) | (mt[0] & 0x7fffffffu);
            mt[623] = mt[396] ^ (y >> 1) ^ mag01[y & 0x1u];
            mti = 0;
        }
        y = mt[mti++];
        y ^= (y >> 11); y ^= (y << 7) & 0x9d2c5680u; y ^= (y << 15) & 0xefc60000u; y ^= (y >> 18);
        return y;
    }
    double uniform() {   // 53-bit, as numpy's random_double
        uint32_t a = next32() >> 5, b = next32() >> 6;
        return (a * 67108864.0 + b) / 9007199254740992.0;
    }
    double gauss() {
        if (has) { has = false; return cached; }
        double x1, x2, r2;
        do {
            x1 = 2.0 * uniform() - 1.0; x2 = 2.0 * uniform() - 1.0; r2 = x1 * x1 + x2 * x2;
        } while (r2 >= 1.0 || r2 == 0.0);
        double f = std::sqrt(-2.0 * std::log(r2) / r2);
        cached = f * x1; has = true;
        return f * x2;
    }
};

// the network as v2.build / v2.arrays make it (cells, edges, walls), plus the kernel's scalar switches
struct Net {
    int ncell = 0, nc = 0, ne = 0;
    std::vector<double> cA, cl, cper, Mw, Bw, Kw, eL, eR, kf, kb, kbl, eaux0;
    std::vector<int> cwall, wm, E;   // E: ne x 3 (kind, a, b)
    int kglot = 0, klip = 0, knos = 0;
    std::vector<double> fp;          // the fold / source parameters (v2.fold_arr), 58 values
    std::vector<double> pcx;         // d72 (V2_PIRIC): per edge, a piriform joint's height (cm; 0 = an ordinary edge)
    double pclo = 0.0, pchi = 0.0;   // the joint's position bounds (cells)
    // scalar switches of run(): the values check() accepts
    double jad = 0, jaq = 0, jlab = 1, floor_ = 1e-4, bll = 0, LG0 = 1.4, rrk = 1, glo = 0, wallg = 0, walld = 1,
           gjet = 0, jtol = 0;
    int kin = 1, slit = 1, wrad = 1, asplp = 1, branch = 1, gate = 1, src = 1, glim = 1, radkin = 0, labfc = 0, jfrom = 4;
    double gfall = 0;
    int disp = 0;
    // a sung line's extras (2026-12-02, the render): cells after the tract whose areas the plan moves (the lateral's
    // pocket, the s / z leak: V2_LATERAL / V2_LEAK), the leak's radiation edge, the pharynx's active expansion (R39)
    int npk = 0, kleak = -1;
    std::vector<double> cexp;        // per tract cell: its share of the expansion volume (empty: none)

    void check() const {
        auto need = [](bool ok, const char* what) { if (!ok) throw std::runtime_error(std::string("v2core: unsupported: ") + what); };
        need((int)fp.size() >= 58, "fp size");
        need(fp[28] > 0.0, "the two-mass folds (only V2_GLOTTIS=geo is ported)");
        need(gate == 1 && glim == 1, "gate / glim other than 1");
        need(src == 1, "V2_SRC=0");
        need(gfall == 0.0, "V2_GATE_FALL");
        need(disp == 0, "V2_DISP=1");
        need(kin == 1 && slit == 1 && branch == 1 && asplp == 1 && wrad == 1, "kin / slit / branch / asplp / wrad off");
        need(radkin == 0, "radkin");
        need(labfc == 0, "V2_LABFC");
        need(gjet > 0.0, "the LeTalker aspiration (V2_GJET=0)");
        need(fp[19] == 0.0 && fp[15] <= 0.5, "fold diagnostics");
        need(fp[20] == 0.0, "V2_DIPLO");
        need(fp[46] == 0.0 && fp[56] == 0.0 && fp[57] == 0.0, "release rules (a held vowel has no release)");
        need(fp[50] == 0.0, "V2_JET2");
        need(fp[54] == 0.0, "V2_LABPOLE2");
        need(fp[24] == 0.0, "V2_PGAPQ");
        need(fp[51] == 0.0, "V2_GJENV");
        need(fp[23] == 0.0, "V2_GJTF");
        need(fp[26] > 0.0 && fp[53] > 0.0 && fp[48] > 0.0, "the source poles V2_GWALL / V2_GPOLE3 / V2_OPOLE off");
    }
};

// per-sample controls (what the numba kernel reads from its arrays at sample n)
struct Ctl {
    const double* A = nullptr;   // the tract's ncell areas now (already interpolated, >= floor)
    double Ltot = 17.0;          // the tract's length now
    double vp = 1e-4;            // the velum port's area now (>= floor)
    double a0 = 0.0;             // the folds' abduction (cm^2)
    double Q = 1.0;              // the pitch command (f0 / F0_Q1)
    double pl = 0.0;             // the lungs' pressure
    double noise = 0.0;          // the jet noise sample (noise[n])
    double noise_g = 0.0;        // the glottal jet's noise sample (noise[(n + N / 2) % N])
    double anoise = 0.0;         // the LeTalker aspiration noise (anoise[n]; multiplied by 0 with GJET on, kept for the limiter)
    double tth = 1.9;            // the incisors' distance behind the lip opening (cm)
    double pgs = 0.0;            // the posterior gap (0: off)
    double vexp = 0.0, dvexp = 0.0;   // R39: the expansion volume now, and its change since the last sample
    double jl = -1.0;            // the lip-edge jet's gain now (V2_LABDENT's jlabs; < 0: the net's jlab)
};

struct Core {
    Net net;
    // state
    std::vector<double> A, l, V, mu, p, wy, wv, uw, u, urad, net_;
    std::vector<double> hsb[5];                // the boundary layer's band memory, band-major (hsb[q][edge])
    std::vector<double> hA, inv2, per;         // per tract cell, per sample: l / (2 A), 1 / A^2, 2 sqrt(pi A)
    std::vector<int> ek[6];                    // the edges of each kind (the order of the flows does not matter)
    double gph = 0, gpt = 0, gjit = 1, gcyc = 0, gon = 0, gam = 0, gshm = 1;
    double ej = 0, ea = 0, ngl = 0, ngw = 0, ng3 = 0, nl1 = 0, nl2 = 0, nl3 = 0, nl4 = 0, am_last = 1.0;
    double vj = 0, ugl = 0;
    double ae, al2, aj, ah[5], fb[5], spm;
    double sy[16], yy16[16];                   // the fold edge's sample points and sin(pi y) at them (fixed)
    std::vector<double> cR, cS;                // per tract cell, per sample: its half of an edge's viscous R and of sl
    std::vector<double> wDM, wDBM;             // per cell: DT / Mw and 1 + DT * Bw / Mw (constants of the wall update)
    std::vector<int> wallc, radc;              // cells with a wall; cells whose wall radiates
    std::vector<int> pk0; std::vector<double> pfr;   // d72: each joint's cell and share now
    LegacyGauss rng;

    // the network's numbers changed (the voice knob glides between bodies of one structure): keep the state, update
    // the cells that are not the tract's (their built areas / lengths) and the wall constants
    void setNet(const Net& n) {
        net = n;
        if ((int)net.pcx.size() != net.ne) net.pcx.assign(net.ne, 0.0);
        for (int c = net.ncell + net.npk; c < net.nc; c++) { A[c] = net.cA[c]; l[c] = net.cl[c]; V[c] = A[c] * l[c]; cellTerms(c); }
        if ((int)net.cexp.size() != net.ncell) net.cexp.assign(net.ncell, 0.0);
        for (int c : wallc) { wDM[c] = DT / net.Mw[c]; wDBM[c] = 1 + DT * net.Bw[c] / net.Mw[c]; }
    }

    void init(const Net& n) {
        n.check();
        net = n;
        int nc = net.nc, ne = net.ne;
        A = net.cA; l = net.cl; V.resize(nc);
        for (int c = 0; c < nc; c++) V[c] = A[c] * l[c];
        mu.assign(nc, 0.0); p.assign(nc, 0.0); wy.assign(nc, 0.0); wv.assign(nc, 0.0); uw.assign(nc, 0.0);
        u.assign(ne, 0.0); urad.assign(ne, 0.0); net_.assign(nc, 0.0);
        for (int q = 0; q < 5; q++) hsb[q].assign(ne, 0.0);
        hA.assign(nc, 0.0); inv2.assign(nc, 0.0); per.assign(nc, 0.0);
        for (int k = 0; k < 6; k++) ek[k].clear();
        for (int j = 0; j < ne; j++) { int kd = net.E[j * 3]; ek[kd >= 0 && kd <= 4 ? kd : 5].push_back(j); }
        gph = gpt = gcyc = gon = gam = 0.0; gjit = 1.0; gshm = 1.0;
        ej = ea = ngl = ngw = ng3 = nl1 = nl2 = nl3 = nl4 = 0.0; am_last = 1.0; vj = ugl = 0.0;
        ae = 1.0 - std::exp(-DT / GATE_TAU);
        al2 = std::exp(-2 * kPi * SRC_LAB * DT);
        aj = std::exp(-2 * kPi * 500.0 * DT);
        const double fcs[5] = {5.0, 800.0, 2000.0, 4000.0, 8000.0};
        const double fbs[5] = {500.0, 1265.0, 2828.0, 5657.0, 11314.0};
        for (int q = 0; q < 5; q++) { ah[q] = 1.0 - std::exp(-2 * kPi * fcs[q] * DT); fb[q] = std::sqrt(fbs[q]); }
        spm = std::sqrt(kPi * RHO * MU);
        for (int iy = 0; iy < 16; iy++) { yy16[iy] = (iy + 0.5) / 16.0; sy[iy] = std::sin(kPi * yy16[iy]); }
        cR.assign(nc, 0.0); cS.assign(nc, 0.0);
        for (int c = 0; c < nc; c++) cellTerms(c);
        if ((int)net.cexp.size() != net.ncell) net.cexp.assign(net.ncell, 0.0);
        pk0.assign(ne, 0); pfr.assign(ne, 0.0);
        if ((int)net.pcx.size() != ne) net.pcx.assign(ne, 0.0);
        wDM.assign(nc, 0.0); wDBM.assign(nc, 0.0); wallc.clear(); radc.clear();
        for (int c = 0; c < nc; c++) {
            if (net.cwall[c] == 1) {
                wDM[c] = DT / net.Mw[c]; wDBM[c] = 1 + DT * net.Bw[c] / net.Mw[c]; wallc.push_back(c);
                if (net.wm[c] == 0) radc.push_back(c);
            }
        }
        if (net.fp[28] > 0.0) rng.seed(7);
    }

    int termsEvery = 1;              // cells' area terms recomputed every n samples (1: always; the render)
    long nstep = 0;
    // a cell's own terms of its edges, from its area and length now
    inline void cellTerms(int c) {
        hA[c] = l[c] / (2 * A[c]); inv2[c] = 1 / (A[c] * A[c]); per[c] = 2 * std::sqrt(kPi * A[c]);
        double aa = std::sqrt(A[c] / kPi), bb = aa;
        if (aa < 0.6) { aa = 0.6; bb = A[c] / (kPi * aa); }
        cR[c] = 0.5 * 2.0 * MU * l[c] * (aa * aa + bb * bb) / (kPi * (aa * aa * aa) * (bb * bb * bb));
        double pe = kPi * (3 * (aa + bb) - std::sqrt((3 * aa + bb) * (aa + 3 * bb)));
        cS[c] = 0.5 * pe * l[c] / (A[c] * A[c]);
    }

    static double visc(double Aa, double ll) {   // visc_nb with slit
        double a = std::sqrt(Aa / kPi), b = a;
        if (a < 0.6) { a = 0.6; b = Aa / (kPi * a); }
        return 2.0 * MU * ll * (a * a + b * b) / (kPi * a * a * a * b * b * b);
    }

    inline double blcorr(int j, double uu, double k, double Rv, double L) const {
        const double h0 = hsb[0][j], h1 = hsb[1][j], h2 = hsb[2][j], h3 = hsb[3][j], h4 = hsb[4][j];
        const double c[5] = {h1 - h0, h2 - h1, h3 - h2, h4 - h3, uu - h4};
        const double cap = 0.2 * L / DT;
        double d = 0.0;
        for (int q = 0; q < 5; q++) {
            const double r = k * fb[q] - Rv;
            const double rr = r > 0 ? (cap < r ? cap : r) : 0.0;   // Python's min(r, cap) where r > 0, else nothing
            d += rr * c[q];
        }
        return d;
    }

    // one sample; returns the radiated outflow (lips + nose + walls), as out[n]. ug / amin out through pointers.
    double step(const Ctl& k, double n_time, double* ug_out = nullptr, double* amin_out = nullptr) {
        const Net& N = net;
        const std::vector<double>& fp = N.fp;
        const int ncell = N.ncell, nc = N.nc, ne = N.ne;
        const double flo = N.floor_;
        // ---- controls: the tract cells take the plan's areas and lengths (extra cells keep theirs) ----
        const int ndyn = ncell + N.npk;
        for (int c = 0; c < ndyn; c++) {
            double a = k.A[c];
            if (a < flo) a = flo;
            A[c] = a; l[c] = c < ncell ? k.Ltot / ncell : N.cl[c];   // d71: extra cells keep their built length
            const double ce_ = c < ncell ? N.cexp[c] : 0.0;
            V[c] = a * l[c] + ce_ * k.vexp;           // R39: the expansion adds volume to the pharynx cells
            if (ce_ != 0.0) mu[c] -= RHO * ce_ * k.dvexp;   // its own displacement (disp 0)
        }
        const double tth = k.tth;
        const double ef_ = ncell - 1 - tth / (k.Ltot / ncell);
        int kt0 = (int)std::floor(ef_); double fr_ = ef_ - kt0;
        if (kt0 > ncell - 1) { kt0 = ncell - 1; fr_ = 0.0; }
        if (kt0 < 4) { kt0 = 4; fr_ = 0.0; }
        const int kt1 = kt0 + 1; const double wt0 = 1.0 - fr_, wt1 = fr_;
        double vp = k.vp; if (vp < flo) vp = flo;
        const double a0 = k.a0, Q = k.Q;
        // ---- the geometric folds (fp[28]) ----
        double f0g = Q * fp[29];
        if (fp[40] > 0.0) {
            double tg_ = n_time;
            f0g += (fp[40] / 50.0) * (f0g / 100.0) * (std::sin(2 * kPi * 12.7 * tg_) + std::sin(2 * kPi * 7.1 * tg_) + std::sin(2 * kPi * 4.7 * tg_));
        }
        f0g *= gjit;
        gph += 2 * kPi * f0g / FS;
        if (gph >= 4 * kPi) gph -= 4 * kPi;
        if (gph - gcyc >= 2 * kPi || gph < gcyc) {
            gcyc = gph - std::fmod(gph, 2 * kPi);
            gjit = 1.0 + fp[41] * rng.gauss();
            // d110: shimmer, the swing's own per-cycle spread (fp[60], sd; 0 = off)
            if (fp.size() > 60 && fp[60] > 0.0) gshm = std::fmax(0.5, 1.0 + fp[60] * rng.gauss());
        }
        double rat = f0g / fp[31];
        if (rat < 0.36) rat = 0.36;
        if (rat > 2.56) rat = 2.56;
        const double Lg_ = fp[30] * std::sqrt(rat), Tg_ = fp[32] * fp[30] / Lg_;
        const double LG = Lg_, d1_ = 0.5 * Tg_, d2_ = 0.5 * Tg_;
        const int ga = N.E[N.kglot * 3 + 1], gb = N.E[N.kglot * 3 + 2];
        const double ptr = p[ga] - p[gb];
        gpt += (ptr - gpt) * (2 * kPi * 30.0 / FS);
        const double ab_ = std::fmax(a0, 0.0) / Lg_;
        const double pth = 980.0 * (fp[43] + fp[44] * ab_ * 10.0);
        const double pon = 10.0 * 980.0 * (0.14 + 0.06 * ((f0g / fp[31]) * (f0g / fp[31]))) + 980.0 * fp[44] * ab_ * 10.0;
        if (fp[45] > 0.0) {
            if (gon == 0.0 && gpt > pon) gon = 1.0;
            if (gon == 1.0 && gpt < pth) gon = 0.0;
        } else gon = 1.0;
        double xm = gon * 0.1 * fp[39] * std::sqrt(std::fmax(gpt - pth, 0.0) / std::fmax(8000.0 - 980.0 * fp[43], 1.0) * fp[30] / Lg_);
        if (fp[47] > 0.0) {
            if (xm > gam) {
                // d110: folds still swinging (gam > 30 % of the target) regrow in fp[61] s, not the start-from-rest time
                const double tau_ = (fp.size() > 61 && fp[61] > 0.0 && gam > 0.3 * xm) ? fp[61] : fp[47];
                gam += (xm - gam) / (tau_ * FS);
            }
            else gam += (xm - gam) / (0.005 * FS);
            xm = gam;
        }
        if (fp[42] > 0.0 && f0g > fp[31]) xm *= std::pow(fp[31] / f0g, fp[42]);
        xm *= gshm;
        double Ag = 0.0, Ag2 = 0.0;
        for (int ie = 0; ie < 2; ie++) {
            double al = gph - (ie == 1 ? fp[35] : 0.0);
            while (al < 0.0) al += 4 * kPi;
            while (al >= 4 * kPi) al -= 4 * kPi;
            double sk = fp[36];
            // d112: the skew grows toward low pitches (fp[62] per octave below fp[63] Hz)
            if (fp.size() > 63 && fp[62] != 0.0) sk = std::fmin(0.9, std::fmax(0.0, sk + fp[62] * std::log2(fp[63] / std::fmax(f0g, 1.0))));
            const double k1 = (0.5 + 0.5 * sk) * kPi, k2 = (1.5 - 0.5 * sk) * kPi, k3 = (2.5 + 0.5 * sk) * kPi, k4 = (3.5 - 0.5 * sk) * kPi;
            double be;
            if (al < k1) be = al / k1 * 0.5 * kPi;
            else if (al < k2) be = 0.5 * kPi + (al - k1) / (k2 - k1) * kPi;
            else if (al < 2 * kPi) be = 1.5 * kPi + (al - k2) / (2 * kPi - k2) * 0.5 * kPi;
            else if (al < k3) be = 2 * kPi + (al - 2 * kPi) / (k3 - 2 * kPi) * 0.5 * kPi;
            else if (al < k4) be = 2.5 * kPi + (al - k3) / (k4 - k3) * kPi;
            else be = 3.5 * kPi + (al - k4) / (4 * kPi - k4) * 0.5 * kPi;
            double sb;
            if (be > 1.5 * kPi && be < 3.5 * kPi) sb = (1 - 0.5 * fp[37]) * (std::sin(be) + 1) - 1;
            else sb = std::sin(be);
            const double xr = (ie == 0 ? fp[33] : fp[34]) + ab_;
            double acc = 0.0;
            for (int iy = 0; iy < 16; iy++) {
                double yy = yy16[iy];
                double xv = xr * (1 - yy) + xm * sy[iy] * sb;
                if (xv > 0) acc += xv;
            }
            double ar = 2 * acc * Lg_ / 16.0;
            if (ie == 0) Ag = ar; else Ag2 = ar;
        }
        const double ch_ = 2 * fp[33] * 0.4 * fp[38];
        double A1 = Ag + ch_, A2 = Ag2 + ch_;
        if (A1 <= 0.0) A1 = -1e-9;
        if (A2 <= 0.0) A2 = -1e-9;
        double Amin = std::fmin(A1, A2);
        const double pg = k.pgs;
        if (pg > 0.0) { A1 = std::fmax(A1, 0.0) + pg; A2 = std::fmax(A2, 0.0) + pg; Amin = std::fmin(A1, A2); }
        // ---- the jet: the narrowest tract cell beyond the larynx ----
        int kmin = N.jfrom; double amin = A[N.jfrom];
        for (int c = N.jfrom + 1; c < ncell; c++) if (A[c] < amin) { amin = A[c]; kmin = c; }
        if (N.jtol > 0.0) {
            for (int c = ncell - 1; c > kmin; c--) if (A[c] <= amin * (1.0 + N.jtol)) { kmin = c; amin = A[c]; break; }
        }
        double sq = 0.0, sd = 0.0, sql = 0.0, sw = 0.0; int eq = -1, ew = -1;
        double ucon = kmin <= ncell - 2 ? u[kmin] : u[N.klip];
        am_last = amin;   // (the onset limit by the gap closing: gate 2 only)
        const bool on_ = amin < 0.5 || ej > 0.0;   // gate 1
        if (on_) {
            const double v_ = std::fmin(vj, std::sqrt(2 * std::fmax(k.pl, 0.0) / RHO));
            double g_ = amin < 0.3 ? 1.0 : (amin > 0.5 ? 0.0 : 0.5 + 0.5 * std::cos(kPi * (amin - 0.3) / 0.2));
            if (N.glo > 0.0 && amin < N.glo) g_ *= amin / N.glo;
            const double tgt = std::sqrt(g_ * RHO * v_ * v_ * std::sqrt(amin / 0.07) * (v_ / C));
            if (tgt > ej) ej += ae * (tgt - ej);   // gate 1, glim 1, no release rule
            else ej = tgt;                         // gfall 0
            const double full = g_ * RHO * v_ * v_ * std::sqrt(amin / 0.07) * (v_ / C);
            g_ = full > 0.0 ? g_ * (ej * ej / full) : 0.0;
            const double dexit = (ncell - (kmin + 1)) * l[0];
            const double rel = dexit - tth;
            double w = 0.0;
            if (0.0 < rel && rel < (tth < 1.0 ? 4.5 : 2.0)) w = std::fmin(1.0, rel / 0.4);
            double dj_ = std::sqrt(4.0 * amin / kPi);
            // wd1 (V2_PALSLIT): the sh / zh channel is a wide slit fp[64] cm across: its corner from its thickness (v2.py)
            if (fp.size() > 64 && fp[64] > 0.0 && tth < 1.0 && rel > 2.0)
                dj_ += std::fmin(1.0, (rel - 2.0) / 0.3) * (std::fmin(dj_, 2.0 * amin / fp[64]) - dj_);
            const double fc_ = 0.15 * v_ / dj_;
            const double a1_ = std::exp(-2 * kPi * std::fmin(std::fmax(fc_, 50.0), 10000.0) * DT);
            nl1 = a1_ * nl1 + (1.0 - a1_) * k.noise; nl2 = al2 * nl2 + (1.0 - al2) * k.noise;
            double nz1 = nl1;
            const double nz2 = nl2;
            {
                const double ao_ = std::exp(-2 * kPi * std::fmin(fp[48] * std::fmax(fc_, 50.0), 20000.0) * DT);
                nl3 = ao_ * nl3 + (1.0 - ao_) * nl1;
                nz1 = nl3 * std::sqrt(1.0 + 1.0 / (fp[48] * fp[48]));
            }
            const double base = g_ * RHO * v_ * v_ * std::sqrt(amin / 0.07);
            sq = (1.0 - w) * N.jaq * ((v_ / C) * (v_ / C)) * base * nz1;
            sd = w * N.jad * (v_ / C) * base * nz1;
            eq = kmin + 1 <= ncell - 2 ? kmin + 1 : -2;
            if (N.wallg > 0.0 && rel > 0.0) {
                sw = (1.0 - w) * N.wallg * N.jad * (v_ / C) * base * nz1;
                ew = kmin + 1 + (int)(N.walld / l[0]);
                if (ew > ncell - 2) { ew = -1; sw = 0.0; }
            }
            const double jl_ = k.jl >= 0.0 ? k.jl : N.jlab;
            if (jl_ != 1.0) {
                double rl = (1.5 * amin - A[ncell - 1]) / (0.45 * amin);
                rl = rl < 0.0 ? 0.0 : (rl > 1.0 ? 1.0 : rl);
                sql = rl * (1.0 - w) * N.jaq * jl_ * ((v_ / C) * (v_ / C)) * base * nz2;
                sq *= (1.0 - rl);
            }
        }
        nl4 = al2 * nl4 + (1.0 - al2) * k.noise;   // V2_JET2's state (off: kept in step with the Python)
        double uasp = 0.0;
        // the tract cells' own terms of their edges (each was computed once per neighbouring edge in the Python)
        // (the live preview may refresh them every few samples: its areas glide slowly; the render: every sample)
        if (termsEvery <= 1 || (nstep++ % termsEvery) == 0) for (int c = 0; c < ndyn; c++) cellTerms(c);
        // ---- edges, kind by kind (each reads only the old pressures and its own old flow) ----
        for (int kk : {1, 0, 2, 3, 4, 5})
        for (int j : ek[kk]) {
            const int kind = kk, a = N.E[j * 3 + 1], b = N.E[j * 3 + 2];
            const double uo = u[j];
            if (kind == 1) {
                const double Lj = RHO * (hA[a] + hA[b]);
                double Rj = 0.0;
                Rj += cR[a]; Rj += cR[b];
                double rk = 0.0;
                {
                    double d = uo > 0 ? inv2[b] - inv2[a] : inv2[a] - inv2[b];
                    if (d > 0) rk = 0.5 * RHO * std::fabs(uo) * d;
                }
                double dp = p[a] - p[b];
                if (a == eq) dp += sq;
                if (a == ew) dp += sw;
                if (a == kt0) dp += sd * wt0;
                else if (a == kt1) dp += sd * wt1;
                if (N.bll > 0) {
                    double sl = 0.0;
                    sl += cS[a]; sl += cS[b];
                    dp -= blcorr(j, uo, N.bll * spm * sl, Rj, Lj);
                }
                u[j] = (uo + DT / Lj * dp) / (1 + DT * (Rj + rk) / Lj);
            } else if (kind == 0) {
                double rk = 0.5 * RHO * std::fabs(uo) * (uo > 0 ? N.kf[j] : N.kb[j]);
                double dp = p[a] - p[b];
                double Lj = N.eL[j], Rj = N.eR[j], kj = N.kbl[j];
                if (a >= 0 && a < ncell && N.eaux0[j] == 0) {
                    Lj = RHO * (l[a] / (2 * A[a]) + N.cl[b] / (2 * N.cA[b]));
                    Rj = N.eR[j] + 0.5 * (visc(A[a], l[a]) - visc(N.cA[a], N.cl[a]));
                    if (kj > 0) {
                        double s0 = N.cper[a] * N.cl[a] / (N.cA[a] * N.cA[a]) + N.cper[b] * N.cl[b] / (N.cA[b] * N.cA[b]);
                        kj = kj * (2 * std::sqrt(kPi * A[a]) * l[a] / (A[a] * A[a]) + N.cper[b] * N.cl[b] / (N.cA[b] * N.cA[b])) / s0;
                    }
                }
                if (N.pcx[j] > 0.0) {
                    // d72 (V2_PIRIC): the fossa's tract end between cells k0, k0 + 1 at its height now
                    double fi = N.pcx[j] / l[0];
                    if (fi < N.pclo) fi = N.pclo;
                    if (fi > N.pchi) fi = N.pchi;
                    int k0 = (int)fi;
                    if (k0 > ncell - 2) k0 = ncell - 2;
                    const double fr = fi - k0;
                    pk0[j] = k0; pfr[j] = fr;
                    const double Ae = (1.0 - fr) * A[k0] + fr * A[k0 + 1];
                    dp = (1.0 - fr) * p[k0] + fr * p[k0 + 1] - p[b];
                    Lj = RHO * (l[k0] / (2 * Ae) + N.cl[b] / (2 * N.cA[b]));
                    Rj = N.eR[j] + 0.5 * (visc(Ae, l[k0]) - visc(N.cA[a], N.cl[a]));
                    kj = N.kbl[j];
                    if (kj > 0) {
                        double s0 = N.cper[a] * N.cl[a] / (N.cA[a] * N.cA[a]) + N.cper[b] * N.cl[b] / (N.cA[b] * N.cA[b]);
                        kj = kj * (2 * std::sqrt(kPi * Ae) * l[k0] / (Ae * Ae) + N.cper[b] * N.cl[b] / (N.cA[b] * N.cA[b])) / s0;
                    }
                }
                if (N.bll > 0 && kj > 0) dp -= blcorr(j, uo, kj, Rj, Lj);
                u[j] = (uo + DT / Lj * dp) / (1 + DT * (Rj + rk) / Lj);
            } else if (kind == 2) {
                const double lp = N.eaux0[j];
                const double Lj = RHO * (lp / vp + l[a] / (2 * A[a]) + l[b] / (2 * A[b]));
                double aa = std::sqrt(vp / kPi), bb = aa;
                if (aa < 0.6) { aa = 0.6; bb = vp / (kPi * aa); }
                const double Rj = 2.0 * MU * lp * (aa * aa + bb * bb) / (kPi * (aa * aa * aa) * (bb * bb * bb));
                u[j] = (uo + DT / Lj * (p[a] - p[b])) / (1 + DT * Rj / Lj);
            } else if (kind == 3) {
                const double Ar = A[a];
                const double RR = N.rrk * 128 * RHO * C / (9 * (kPi * kPi) * Ar), LR = 8 * RHO / (3 * kPi * std::sqrt(kPi * Ar));
                const double Lj = RHO * l[a] / (2 * Ar);
                const double rk = 0.0;   // radkin 0
                const double g = DT * RR / LR;
                const double Re_ = RR / (1 + g);
                double ps = (eq == -2 && j == N.klip ? sq : 0.0) + (j == N.klip ? sql : 0.0);
                if (j == N.klip) {
                    if (kt0 == ncell - 1) ps += sd * wt0;
                    else if (kt1 == ncell - 1) ps += sd * wt1;
                }
                u[j] = (uo + DT / Lj * (p[a] + ps + Re_ * urad[j])) / (1 + DT * (Re_ + rk) / Lj);
                urad[j] = (urad[j] + g * u[j]) / (1 + g);
            } else if (kind == 4) {
                if (Amin <= 1e-6) u[j] = 0.0;
                else {
                    const double A1c = std::fmax(A1, 1e-4), A2c = std::fmax(A2, 1e-4);
                    const double Lj = RHO * (d1_ / A1c + d2_ / A2c + l[a] / (2 * A[a]) + l[b] / (2 * A[b]));
                    const double Rj = 12 * MU * LG * LG * (d1_ / (A1c * A1c * A1c) + d2_ / (A2c * A2c * A2c));
                    const double rk = 0.5 * RHO * std::fabs(uo) * 1.37 / (Amin * Amin);
                    const double Re = RHO * ugl / (MU * LG);
                    uasp = std::fmax(Re * Re - 1200.0 * 1200.0, 0.0);
                    {
                        double sa = std::sqrt(uasp);
                        if (sa > ea) ea += ae * (sa - ea);
                        else ea = sa;
                        uasp = ea * ea;
                    }
                    uasp *= k.anoise;
                    // V2_GJET: the glottal jet's noise replaces the flow source
                    uasp = 0.0;
                    const double vg = std::fmin(ugl / Amin, std::sqrt(2 * std::fabs(k.pl) / RHO));
                    const double fcg = 0.15 * vg / std::sqrt(4.0 * Amin / kPi);
                    const double ag_ = std::exp(-2 * kPi * std::fmin(std::fmax(fcg, 50.0), 10000.0) * DT);
                    ngl = ag_ * ngl + (1.0 - ag_) * k.noise_g;
                    const double aw_ = std::exp(-2 * kPi * std::fmin(std::fmax(fp[26] * fcg, 50.0), 10000.0) * DT);
                    ngw = aw_ * ngw + (1.0 - aw_) * ngl;
                    const double a3_ = std::exp(-2 * kPi * std::fmin(std::fmax(fp[53] * fcg, 50.0), 15000.0) * DT);
                    ng3 = a3_ * ng3 + (1.0 - a3_) * ngw;
                    const double ngl_s = ng3 * std::sqrt(1.0 + 1.0 / (fp[26] * fp[26])) * std::sqrt(1.0 + 1.0 / (fp[53] * fp[53]));
                    const double aq_ = Amin;
                    double amp_g = N.gjet * N.jad * (vg / C) * RHO * vg * vg * std::sqrt(aq_ / 0.07);
                    if (fp[52] > 0.0) {
                        const double Reg = RHO * ugl / (MU * LG);
                        amp_g = amp_g * std::fmax(fp[55], 1.0 - ((fp[52] / std::fmax(Reg, 1e-6)) * (fp[52] / std::fmax(Reg, 1e-6))));
                    }
                    double sg = amp_g * ngl_s;
                    if (fp[17] > 0.0) {
                        const double rc_ = fp[17] / std::fmax(RHO * vg * aq_ / (MU * LG), 1e-9);
                        sg *= 1.0 + fp[18] * std::fmax(0.0, 1.0 - rc_ * rc_);
                    }
                    u[j] = (uo + DT / Lj * (p[a] - p[b] + sg)) / (1 + DT * (Rj + rk) / Lj);
                }
            } else {
                u[j] = (uo + DT / N.eL[j] * (k.pl - p[b])) / (1 + DT * N.eR[j] / N.eL[j]);
            }
        }
        if (N.bll > 0) {                             // the boundary layer's history (read only by it: skipped when off)
            const double* __restrict uu = u.data();
            for (int q = 0; q < 5; q++) {            // band-major: vectorises
                double* __restrict h = hsb[q].data(); const double a_ = ah[q];
                for (int j = 0; j < ne; j++) h[j] += a_ * (uu[j] - h[j]);
            }
        }
        ucon = kmin <= ncell - 2 ? u[kmin] : u[N.klip];
        vj = aj * vj + (1 - aj) * std::fmax(ucon, 0.0) / amin;
        ugl = aj * ugl + (1 - aj) * std::fabs(u[N.kglot]);
        // ---- continuity ----
        for (int c = 0; c < nc; c++) net_[c] = 0.0;
        for (int j = 0; j < ne; j++) {
            const int a = N.E[j * 3 + 1], b = N.E[j * 3 + 2];
            if (N.pcx[j] > 0.0) { net_[pk0[j]] -= (1.0 - pfr[j]) * u[j]; net_[pk0[j] + 1] -= pfr[j] * u[j]; }   // d72
            else if (a >= 0) net_[a] -= u[j];
            if (b >= 0) net_[b] += u[j];
        }
        net_[ga] -= uasp; net_[gb] += uasp;
        for (int c = 0; c < nc; c++) {
            double uth = 0.0;
            if (N.bll > 0 && N.cwall[c] == 1) {
                double pe = c >= ncell ? N.cper[c] : per[c];
                uth = N.bll * pe * l[c] * (1.4 - 1.0) / (RHO * C * C) * std::sqrt(kPi * 781.0 * 0.22) * p[c];
            }
            mu[c] += DT * RHO * (net_[c] - uw[c] - uth);
            p[c] = C * C * mu[c] / V[c];
        }
        // ---- walls ----
        for (int c : wallc) {
            double pw = c >= ncell ? N.cper[c] : per[c];
            double S = pw * l[c];
            wv[c] = (wv[c] + wDM[c] * (p[c] - N.Kw[c] * wy[c])) / wDBM[c];
            wy[c] += DT * wv[c];
            uw[c] = S * wv[c];
        }
        // ---- folds: with the geometric folds (fp[28]) the two-mass state feeds nothing back (A1 / A2 come from the
        //      prescribed motion above), so it is not integrated here ----
        double o_ = u[N.klip] + u[N.knos];
        if (N.kleak >= 0) o_ += u[N.kleak];          // d71: the leak's own radiation
        for (int c : radc) o_ += uw[c];
        if (ug_out) *ug_out = u[N.kglot];
        if (amin_out) *amin_out = Amin;
        return o_;
    }
};

}  // namespace spk

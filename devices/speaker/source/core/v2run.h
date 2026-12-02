// Speaker: a whole sung line through the C++ core (2026-12-02, the render's physics). The per-sample controls are made
// exactly as prototype/v2.py `run` makes them before its physics: the plan's frames interpolated by the monotone cubic
// (areas, the tract's length, the velum port), the floor, a stop's release opening at its measured rate (D24, the
// release arrays of v2.release_arrays), the incisors' position between frames (V2_TEETHI), the pocket / leak cells
// after the tract, the pharynx's active expansion; then spk::Core::step (v2core.h) per sample.
// Header-only C++17. Used by the render through a C interface (spkcore.cpp, loaded by prototype/v2.py) and by tools.
#pragma once
#include <cstdint>
#include <vector>

#include "v2core.h"

namespace spk {

struct LineIn {
    int N = 0; double spf = 1760.0;
    int nf = 0, ncol = 0;                       // the plan's frames; Af / Am have ncol columns (ncell + npk)
    const double *Af = nullptr, *Am = nullptr, *Lf = nullptr, *Lm = nullptr, *vpf = nullptr, *vpm = nullptr;
    int nteeth = 0; const double* teeth = nullptr;
    const double *a0s = nullptr, *qs = nullptr, *pls = nullptr, *noise = nullptr, *anoise = nullptr, *pgs = nullptr;
    const double* vexp = nullptr;               // R39 expansion volume per sample (nullptr: none)
    const double* jlabs = nullptr;              // the lip-edge jet's gain per sample (nullptr: the net's jlab)
    const int64_t* rel_idx = nullptr;           // per sample: the release in force (-1: none)
    int nrel = 0, relcols = 0;
    const int64_t *rel_lo = nullptr, *rel_hi = nullptr, *rel_n0 = nullptr;
    const double *rel_rate = nullptr, *rel_cap = nullptr;   // rel_cap: nrel x relcols
};

// -> 0, or throws std::runtime_error (an unsupported configuration: the caller keeps the Python kernel)
inline int runLine(const Net& net, const LineIn& in, double* out, double* ug, double* ag) {
    Core core;
    core.init(net);
    const int ncell = net.ncell, ndyn = ncell + net.npk, ncol = in.ncol;
    if (ncol < ndyn) throw std::runtime_error("v2run: the plan's frames have fewer columns than the moving cells");
    const double flo = net.floor_;
    const bool teethi = net.fp[49] > 0.0;
    const bool follow = net.fp[57] > 0.0;
    std::vector<double> area(ndyn);
    double vprev = 0.0;
    for (int n = 0; n < in.N; n++) {
        const double fr = n / in.spf;
        int i0 = (int)fr;
        if (i0 >= in.nf - 1) i0 = in.nf - 2;
        double s = fr - i0;
        if (s > 1.0) s = 1.0;
        // v2.run's s ** 2, s ** 3 (numba: products by repeated squaring, s * (s * s))
        const double s2 = s * s, s3 = s * s2;
        const double h00 = 2 * s3 - 3 * s2 + 1, h10 = s3 - 2 * s2 + s, h01 = -2 * s3 + 3 * s2, h11 = s3 - s2;
        const double Ltot = h00 * in.Lf[i0] + h10 * in.Lm[i0] + h01 * in.Lf[i0 + 1] + h11 * in.Lm[i0 + 1];
        const double* f0 = in.Af + (size_t)i0 * ncol; const double* f1 = in.Af + (size_t)(i0 + 1) * ncol;
        const double* m0 = in.Am + (size_t)i0 * ncol; const double* m1 = in.Am + (size_t)(i0 + 1) * ncol;
        const int64_t ri = in.rel_idx ? in.rel_idx[n] : -1;
        for (int c = 0; c < ndyn; c++) {
            double a = h00 * f0[c] + h10 * m0[c] + h01 * f1[c] + h11 * m1[c];
            if (a < flo) a = flo;
            if (ri >= 0 && in.rel_lo[ri] <= c && c <= in.rel_hi[ri]) {
                // D24: a stop's release opens at the measured rate (v2.run; d68's follow rule as there)
                double ra = std::fabs(in.rel_rate[ri]) * (double)(n - in.rel_n0[ri]);
                const double cap = in.rel_cap[(size_t)ri * in.relcols + c];
                if (ra > cap && !(follow && in.rel_rate[ri] > 0.0)) ra = cap;
                if (follow && in.rel_rate[ri] > 0.0) {
                    if (ra < a && (n - in.rel_n0[ri]) >= 0) a = ra > flo ? ra : flo;
                } else if (ra > a) a = ra;
            }
            area[c] = a;
        }
        Ctl k;
        k.A = area.data(); k.Ltot = Ltot;
        k.vp = h00 * in.vpf[i0] + h10 * in.vpm[i0] + h01 * in.vpf[i0 + 1] + h11 * in.vpm[i0 + 1];
        k.a0 = in.a0s[n]; k.Q = in.qs[n]; k.pl = in.pls[n]; k.noise = in.noise[n];
        k.noise_g = in.noise[(n + in.N / 2) % in.N]; k.anoise = in.anoise[n];
        k.pgs = in.pgs ? in.pgs[n] : 0.0;
        const int ti = i0 < in.nteeth - 1 ? i0 : in.nteeth - 1;
        k.tth = in.teeth[ti];
        if (teethi && i0 + 1 < in.nteeth) k.tth = (1.0 - s) * in.teeth[i0] + s * in.teeth[i0 + 1];
        if (in.vexp) { k.vexp = in.vexp[n]; k.dvexp = in.vexp[n] - (n > 0 ? vprev : 0.0); vprev = in.vexp[n]; }
        if (in.jlabs) k.jl = in.jlabs[n];
        double amin = 0.0;
        out[n] = core.step(k, n / FS, &ug[n], &amin);
        ag[n] = amin;
    }
    return 0;
}

}  // namespace spk

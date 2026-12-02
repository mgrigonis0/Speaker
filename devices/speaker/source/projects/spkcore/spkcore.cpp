// spkcore: the C interface the render's Python (prototype/v2.py) loads with ctypes to run a sung line's physics in C++
// (source/core/v2run.h). Built as a shared library (libspkcore.so / .dylib) next to the model; if it is missing or
// refuses a configuration, v2.py runs its own numba kernel instead.
#include <cstring>
#include <exception>

#include "../../core/v2run.h"
#include "../../core/version.h"

extern "C" {

// the network and the kernel's switches, as v2.synth passes them to v2.run (int arrays are int64)
struct SpkNet {
    int ncell, nc, ne, npk, kleak, kglot, klip, knos;
    const double *cA, *cl, *cper, *Mw, *Bw, *Kw, *eL, *eR, *kf, *kb, *kbl, *eaux; int eaux_cols;
    const int64_t *cwall, *wm, *E;
    const double* fp; int nfp;
    const double* pcx; double pclo, pchi;
    const double* cexp;
    double jad, jaq, jlab, floor_, bll, LG0, rrk, glo, wallg, walld, gjet, jtol, gfall;
    int kin, slit, wrad, asplp, branch, gate, src, glim, radkin, labfc, jfrom, disp;
};

static char s_err[512];

const char* spk_version() { return spk::VERSION; }
const char* spk_error() { return s_err; }

// -> 0 (out / ug / ag filled), 1 (unsupported or failed: spk_error() says why)
int spk_run_line(const SpkNet* n, const spk::LineIn* in, double* out, double* ug, double* ag) {
    try {
        spk::Net net;
        net.ncell = n->ncell; net.nc = n->nc; net.ne = n->ne; net.npk = n->npk; net.kleak = n->kleak;
        net.kglot = n->kglot; net.klip = n->klip; net.knos = n->knos;
        net.cA.assign(n->cA, n->cA + n->nc); net.cl.assign(n->cl, n->cl + n->nc); net.cper.assign(n->cper, n->cper + n->nc);
        net.Mw.assign(n->Mw, n->Mw + n->nc); net.Bw.assign(n->Bw, n->Bw + n->nc); net.Kw.assign(n->Kw, n->Kw + n->nc);
        net.eL.assign(n->eL, n->eL + n->ne); net.eR.assign(n->eR, n->eR + n->ne); net.kf.assign(n->kf, n->kf + n->ne);
        net.kb.assign(n->kb, n->kb + n->ne); net.kbl.assign(n->kbl, n->kbl + n->ne);
        net.eaux0.resize(n->ne);
        for (int j = 0; j < n->ne; j++) net.eaux0[j] = n->eaux[(size_t)j * n->eaux_cols];
        for (int c = 0; c < n->nc; c++) { net.cwall.push_back((int)n->cwall[c]); net.wm.push_back((int)n->wm[c]); }
        for (int j = 0; j < 3 * n->ne; j++) net.E.push_back((int)n->E[j]);
        net.fp.assign(n->fp, n->fp + n->nfp);
        if (n->pcx) net.pcx.assign(n->pcx, n->pcx + n->ne);
        net.pclo = n->pclo; net.pchi = n->pchi;
        if (n->cexp) net.cexp.assign(n->cexp, n->cexp + n->ncell);
        net.jad = n->jad; net.jaq = n->jaq; net.jlab = n->jlab; net.floor_ = n->floor_; net.bll = n->bll; net.LG0 = n->LG0;
        net.rrk = n->rrk; net.glo = n->glo; net.wallg = n->wallg; net.walld = n->walld; net.gjet = n->gjet; net.jtol = n->jtol;
        net.gfall = n->gfall; net.kin = n->kin; net.slit = n->slit; net.wrad = n->wrad; net.asplp = n->asplp;
        net.branch = n->branch; net.gate = n->gate; net.src = n->src; net.glim = n->glim; net.radkin = n->radkin;
        net.labfc = n->labfc; net.jfrom = n->jfrom; net.disp = n->disp;
        spk::runLine(net, *in, out, ug, ag);
        s_err[0] = 0;
        return 0;
    } catch (std::exception& e) {
        std::strncpy(s_err, e.what(), sizeof s_err - 1); s_err[sizeof s_err - 1] = 0;
        return 1;
    }
}

}

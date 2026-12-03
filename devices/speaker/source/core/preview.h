// Speaker: the live preview (2026-12-02). The body's physics (v2core.h, verified against the Python) sustaining a
// vowel while a knob is held, its controls taken from the planner's own tables (data/preview_tables.txt, written by
// tools/core/make_preview_tables.py) and the knobs:
//   voice   V2_VOICE        -0.5 .. 0.5   the body's size (networks interpolated between five built voices)
//   larynx  V2_LARYNX (cm)   0 .. 1.6     the throat's shape and length (tables)
//   jaw     SINGJAW (cm)     0 .. 1       the vowel's shape (tables; the jaw is unfinished in the model)
//   vowel   ah eh ee oo                   glides over 0.1 s when changed
//   breath  cmH2O            2 .. 12      the lungs' pressure (the body's 5.7 at default)
//   folds   -1 .. 1                       pressed (the chink closes, fp[38] -> 0) .. breathy (a rest gap up to 0.12 cm^2)
//   vibrato cents            0 .. 60      the reflex resonator's depth (SPEAKER_VIB=2; the body's median 18)
//   note    midi
// What differs from a render (said here, not hidden): the pitch is the planner's map without the ear's passes (no
// correction loop); the noise is drawn here (same filter, other samples); the vowel's areas are held (no plan); with
// 52 cells for every voice the deeper voices' piriform branches attach one cell higher (make_preview_tables.py).
// Header-only C++17; no allocation in process() (sizes fixed in load()).
#pragma once
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <atomic>
#include <vector>

#include "v2core.h"

namespace spk {

struct Shape { std::vector<double> A; double Ltot = 0, vp = 0, tth = 0, a0 = 0, pg = 0; std::vector<double> cmd, pl; };

struct Tables {
    std::vector<double> voices, larynx, jaw, notes;
    std::vector<std::string> vowels;
    std::vector<Net> nets;                       // per voice
    std::vector<double> F0_Q1, FOLD_L, PGAP, raddir;
    std::vector<Shape> shapes;                   // [v][l][j][vowel]
    double sos[2][6] = {{0}}, noise_gain = 1.0;
    int ncell = 0;

    const Shape& at(int v, int l, int j, int w) const {
        return shapes[(((size_t)v * larynx.size() + l) * jaw.size() + j) * vowels.size() + w];
    }

    bool load(const std::string& path, std::string* err = nullptr) {
        std::ifstream f(path);
        if (!f) { if (err) *err = "cannot open " + path; return false; }
        std::string line; int cur_v = -1; Shape* cur_s = nullptr;
        std::map<std::string, std::vector<double>> vals;
        auto nums = [](std::istringstream& is, int n) { std::vector<double> x(n); for (int i = 0; i < n; i++) is >> x[i]; return x; };
        shapes.clear(); nets.clear();
        while (std::getline(f, line)) {
            if (line.empty() || line[0] == '#') continue;
            std::istringstream is(line); std::string key; is >> key;
            if (key == "vowels") { int n; is >> n; vowels.resize(n); for (auto& w : vowels) is >> w; continue; }
            if (key == "voice") { nets.emplace_back(); cur_v = (int)nets.size() - 1; continue; }
            if (key == "shape") { shapes.emplace_back(); cur_s = &shapes.back(); continue; }
            int n; is >> n; std::vector<double> x = nums(is, n);
            if (key == "voices") voices = x;
            else if (key == "larynx") larynx = x;
            else if (key == "jaw") jaw = x;
            else if (key == "notes") notes = x;
            else if (key == "noise.sos") { for (int i = 0; i < 12; i++) sos[i / 6][i % 6] = x[i]; }
            else if (key == "noise.gain") noise_gain = x[0];
            else if (key.rfind("net.", 0) == 0 && cur_v >= 0) {
                Net& N = nets[cur_v]; std::string k = key.substr(4);
                auto I = [&](std::vector<int>& d) { d.assign(x.begin(), x.end()); };
                if (k == "cA") N.cA = x; else if (k == "cl") N.cl = x; else if (k == "cper") N.cper = x;
                else if (k == "Mw") N.Mw = x; else if (k == "Bw") N.Bw = x; else if (k == "Kw") N.Kw = x;
                else if (k == "eL") N.eL = x; else if (k == "eR") N.eR = x; else if (k == "kf") N.kf = x;
                else if (k == "kb") N.kb = x; else if (k == "kbl") N.kbl = x; else if (k == "fp") N.fp = x;
                else if (k == "eaux0") N.eaux0 = x; else if (k == "pcx") N.pcx = x;
                else if (k == "pclo") N.pclo = x[0]; else if (k == "pchi") N.pchi = x[0];
                else if (k == "cwall") I(N.cwall); else if (k == "wm") I(N.wm); else if (k == "E") I(N.E);
                else if (k == "ncell") N.ncell = (int)x[0]; else if (k == "kglot") N.kglot = (int)x[0];
                else if (k == "klip") N.klip = (int)x[0]; else if (k == "knos") N.knos = (int)x[0];
                else if (k == "jfrom") N.jfrom = (int)x[0]; else if (k == "kin") N.kin = (int)x[0];
                else if (k == "slit") N.slit = (int)x[0]; else if (k == "wrad") N.wrad = (int)x[0];
                else if (k == "asplp") N.asplp = (int)x[0]; else if (k == "branch") N.branch = (int)x[0];
                else if (k == "gate") N.gate = (int)x[0]; else if (k == "src") N.src = (int)x[0];
                else if (k == "glim") N.glim = (int)x[0]; else if (k == "radkin") N.radkin = (int)x[0];
                else if (k == "labfc") N.labfc = (int)x[0]; else if (k == "disp") N.disp = (int)x[0];
                else if (k == "jad") N.jad = x[0]; else if (k == "jaq") N.jaq = x[0]; else if (k == "jlab") N.jlab = x[0];
                else if (k == "floor") N.floor_ = x[0]; else if (k == "bll") N.bll = x[0]; else if (k == "LG0") N.LG0 = x[0];
                else if (k == "rrk") N.rrk = x[0]; else if (k == "glo") N.glo = x[0]; else if (k == "wallg") N.wallg = x[0];
                else if (k == "walld") N.walld = x[0]; else if (k == "gjet") N.gjet = x[0]; else if (k == "jtol") N.jtol = x[0];
                else if (k == "gfall") N.gfall = x[0];
            }
            else if (key == "F0_Q1") F0_Q1.push_back(x[0]);
            else if (key == "FOLD_L") FOLD_L.push_back(x[0]);
            else if (key == "PGAP") PGAP.push_back(x[0]);
            else if (key == "raddir") raddir.push_back(x[0]);
            else if (cur_s) {
                if (key == "A") cur_s->A = x; else if (key == "Ltot") cur_s->Ltot = x[0]; else if (key == "vp") cur_s->vp = x[0];
                else if (key == "tth") cur_s->tth = x[0]; else if (key == "a0") cur_s->a0 = x[0]; else if (key == "pg") cur_s->pg = x[0];
                else if (key == "cmd") cur_s->cmd = x; else if (key == "pl") cur_s->pl = x;
            }
        }
        for (auto& N : nets) { N.nc = (int)N.cA.size(); N.ne = (int)N.E.size() / 3; }
        ncell = nets.empty() ? 0 : nets[0].ncell;
        size_t want = voices.size() * larynx.size() * jaw.size() * vowels.size();
        if (nets.size() != voices.size() || shapes.size() != want || ncell <= 0) {
            if (err) { *err = "tables incomplete"; } return false;
        }
        return true;
    }
};

// a position on a grid axis: lower index and weight
static inline void locate(const std::vector<double>& ax, double x, int& i, double& t) {
    if (x <= ax.front()) { i = 0; t = 0.0; return; }
    if (x >= ax.back()) { i = (int)ax.size() - 2; t = 1.0; return; }
    i = 0; while (x > ax[i + 1]) i++;
    t = (x - ax[i]) / (ax[i + 1] - ax[i]);
}

struct Biquad { double b0, b1, b2, a1, a2, z1 = 0, z2 = 0;
    double run(double x) { double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; } };   // sosfilt's form

struct Knobs { double voice = 0.0, larynx = 0.8, jaw = 0.0, breath = 5.7, folds = 0.0, vibrato = 18.0, note = 50.0;
               int vowel = 0; };

struct Preview {
    static int TERMS_EVERY;          // the cells' area terms every n samples (the areas glide over 64-sample blocks)
    const Tables* T = nullptr;
    Core core;
    Net blend;                                    // the network at the current voice
    Knobs target, cur;                            // the knobs as set, as smoothed
    double wv[4] = {1, 0, 0, 0};                  // the vowels' weights (glide)
    double hostSR = 44100.0;
    bool running = false, want = false;
    double lungs = 0.0;                           // 0..1: the breath's envelope (fade in / out)
    long long n = 0;
    // noise
    LegacyGauss g1, g2; Biquad nf1[2], nf2[2];
    // vibrato (the reflex resonator, SPEAKER_VIB=2) at the control rate
    double vx = 0, vv = 0, vph = 0, vrms = 1.0; LegacyGauss gv;
    // output: d/dt, the direction filter, low-pass, resampling
    double o_prev = 0, rz = 0; Biquad lp[4];                  // the low-pass before resampling
    std::vector<double> ring; int rpos = 0; double rd = 0.0, step = 4.0; long long written = 0;
    std::vector<double> Ablk0, Ablk1, area;       // the tract's areas at the block's ends, per sample
    double L0 = 0, L1 = 0, vp0 = 0, vp1 = 0, tth0 = 0, tth1 = 0, Q0 = 0, Q1 = 0, pl0 = 0, pl1 = 0, a00 = 0, a01 = 0, pg0 = 0, pg1 = 0;
    double outGain = 1.0;
    double netVoice = 1e9, netFolds = 1e9;
    bool light = false;                           // the light preview: no boundary-layer friction (26 % cheaper, brighter:
                                                  // +1..5 dB above 1 kHz on a held ah); chosen by benchmark() at load
    static constexpr int BLK = 64;                // core samples per control update (0.36 ms)

    bool setup(const Tables* tables, double sr) {
        T = tables; hostSR = sr; step = FS / sr;
        blend = T->nets[0];
        mixNet(cur.voice);
        core.init(blend); core.termsEvery = TERMS_EVERY;
        int nc = T->ncell;
        Ablk0.assign(nc, 0.0); Ablk1.assign(nc, 0.0); area.assign(nc, 0.0);
        for (int k = 0; k < 2; k++) {
            nf1[k] = Biquad{T->sos[k][0], T->sos[k][1], T->sos[k][2], T->sos[k][4], T->sos[k][5]};
            nf2[k] = nf1[k];
        }
        g1.seed(23); g2.seed(24); gv.seed(1000);
        for (int i = 0; i < 20000; i++) vibStep(BLK / FS);            // settle the vibrato's level estimate (7 s)
        // the low-pass before resampling: 8th-order Butterworth at 0.42 of the host rate (4 biquads, bilinear with
        // pre-warping), 20 multiplies a sample (a 127-tap FIR cost 127)
        {
            const double fc = 0.42 * sr, K = std::tan(kPi * fc / FS);
            for (int q = 0; q < 4; q++) {
                const double th = kPi * (2.0 * q + 1.0) / 16.0, a1 = 2.0 * std::sin(th);   // pole pair q of 8
                const double nrm = 1.0 / (1.0 + a1 * K + K * K);
                lp[q] = Biquad{K * K * nrm, 2 * K * K * nrm, K * K * nrm, 2 * (K * K - 1) * nrm, (1 - a1 * K + K * K) * nrm};
            }
        }
        ring.assign(4096, 0.0); rpos = 0; rd = 0.0; written = 0;
        computeControls(Ablk0, L0, vp0, tth0, Q0, pl0, a00, pg0);
        return true;
    }

    void mixNet(double voice) {
        int i; double t; locate(T->voices, voice, i, t);
        const Net &A = T->nets[i], &B = T->nets[i + 1];
        auto mix = [t](std::vector<double>& d, const std::vector<double>& a, const std::vector<double>& b) {
            d.resize(a.size()); for (size_t k = 0; k < a.size(); k++) d[k] = a[k] + t * (b[k] - a[k]); };
        mix(blend.cA, A.cA, B.cA); mix(blend.cl, A.cl, B.cl); mix(blend.cper, A.cper, B.cper);
        mix(blend.Mw, A.Mw, B.Mw); mix(blend.Bw, A.Bw, B.Bw); mix(blend.Kw, A.Kw, B.Kw);
        mix(blend.eL, A.eL, B.eL); mix(blend.eR, A.eR, B.eR); mix(blend.kf, A.kf, B.kf); mix(blend.kb, A.kb, B.kb);
        mix(blend.kbl, A.kbl, B.kbl); mix(blend.fp, A.fp, B.fp); mix(blend.eaux0, A.eaux0, B.eaux0);
        blend.LG0 = A.LG0 + t * (B.LG0 - A.LG0);
    }

    double lerpv(const std::vector<double>& v, double x) const { int i; double t; locate(T->voices, x, i, t); return v[i] + t * (v[i + 1] - v[i]); }

    // the controls at the current (smoothed) knobs: trilinear over voice x larynx x jaw, weighted over the vowels
    void computeControls(std::vector<double>& A, double& L, double& vp, double& tth, double& Q, double& pl, double& a0, double& pg) {
        int iv, il, ij; double tv, tl, tj;
        locate(T->voices, cur.voice, iv, tv); locate(T->larynx, cur.larynx, il, tl); locate(T->jaw, cur.jaw, ij, tj);
        int in_; double tn; locate(T->notes, cur.note, in_, tn);
        std::fill(A.begin(), A.end(), 0.0); L = vp = tth = 0; double cmd = 0, plt = 0;
        for (int w = 0; w < 4; w++) {
            if (wv[w] <= 0.0) continue;
            for (int c = 0; c < 8; c++) {
                int dv = c & 1, dl = (c >> 1) & 1, dj = (c >> 2) & 1;
                double k = wv[w] * (dv ? tv : 1 - tv) * (dl ? tl : 1 - tl) * (dj ? tj : 1 - tj);
                if (k == 0.0) continue;
                const Shape& S = T->at(iv + dv, il + dl, ij + dj, w);
                for (size_t q = 0; q < A.size(); q++) A[q] += k * S.A[q];
                L += k * S.Ltot; vp += k * S.vp; tth += k * S.tth;
                cmd += k * (S.cmd[in_] + tn * (S.cmd[in_ + 1] - S.cmd[in_]));
                plt += k * (S.pl[in_] + tn * (S.pl[in_ + 1] - S.pl[in_]));
            }
        }
        const double f0 = 440.0 * std::pow(2.0, (cur.note - 69.0) / 12.0) * std::pow(2.0, vibCents() / 1200.0);
        Q = f0 * cmd / lerpv(T->F0_Q1, cur.voice);
        pl = plt * (cur.breath / 5.7) * lungs;
        const double FL = lerpv(T->FOLD_L, cur.voice), PG = lerpv(T->PGAP, cur.voice);
        const double add = cur.folds > 0 ? 0.12 * cur.folds : 0.0;     // breathy: a rest gap (cm^2 at the man's size)
        double a = add * FL; pg = std::min(std::max(a, 0.0), PG * FL); a0 = a - pg;
    }

    // d76 (the body's defaults since 2026-12-03): rate 5.215 Hz, Q 1.604, sine share 0.954 (VocalSet's trained men)
    static constexpr double VIB_RATE = 5.215, VIB_Q = 1.604, VIB_SINE = 0.954;
    double vibCents() const { return cur.vibrato / std::sqrt(2.0) * (std::sqrt(1 - VIB_SINE * VIB_SINE) * vx / vrms + VIB_SINE * std::sqrt(2.0) * std::sin(vph)); }

    // the vibrato's resonator, one control step (dt): x'' + (w / Q) x' + w^2 x = noise (as score.vibrato2, VIB2 rate / Q)
    void vibStep(double dt) {
        const double w = 2 * kPi * VIB_RATE, Qv = VIB_Q;
        double nz = gv.gauss() * std::sqrt(0.0099772 / dt);           // the Python's white noise per 1 / CPS step, scaled
        vv += dt * (-(w / Qv) * vv - w * w * vx + nz * w * w * 0.5);
        vx += dt * vv;
        vrms = std::sqrt(std::max(0.999 * vrms * vrms + 0.001 * vx * vx, 1e-12));
        vph += 2 * kPi * VIB_RATE * dt; if (vph > 2 * kPi) vph -= 2 * kPi;
    }

    void smoothKnobs(double dt) {
        const double a = 1.0 - std::exp(-dt / 0.03);                 // 30 ms
        cur.voice += a * (target.voice - cur.voice); cur.larynx += a * (target.larynx - cur.larynx);
        cur.jaw += a * (target.jaw - cur.jaw); cur.breath += a * (target.breath - cur.breath);
        cur.folds += a * (target.folds - cur.folds); cur.vibrato += a * (target.vibrato - cur.vibrato);
        cur.note += (1.0 - std::exp(-dt / 0.010)) * (target.note - cur.note);   // legato: 90 % in ~25 ms
        const double av = 1.0 - std::exp(-dt / 0.04);                // the vowel glide (~0.1 s to 90 %)
        for (int w = 0; w < 4; w++) wv[w] += av * ((w == target.vowel ? 1.0 : 0.0) - wv[w]);
        const double al = 1.0 - std::exp(-dt / (want ? 0.08 : 0.12));
        lungs += al * ((want ? 1.0 : 0.0) - lungs);
        if (lungs < 1e-4 && !want) lungs = 0.0;
    }

    double noiseSample(LegacyGauss& g, Biquad* f) { double x = g.gauss(); x = f[0].run(x); x = f[1].run(x); return x * T->noise_gain; }

    // fill out[nOut] at the host rate
    void process(float* out, int nOut) {
        if (snapNote.exchange(false)) cur.note = target.note;
        if (!want && lungs == 0.0 && !running) { for (int i = 0; i < nOut; i++) out[i] = 0.0f; return; }
        running = true;
        for (int i = 0; i < nOut; i++) {
            while (written < (long long)std::floor(rd) + 3) runBlock();
            // cubic (Hermite) read between the low-passed core samples
            long long k = (long long)std::floor(rd); double f = rd - k;
            auto R = [&](long long m) { return ring[(size_t)(m & 4095)]; };
            double xm1 = R(k - 1), x0 = R(k), x1 = R(k + 1), x2 = R(k + 2);
            double c1 = 0.5 * (x1 - xm1), c2 = xm1 - 2.5 * x0 + 2 * x1 - 0.5 * x2, c3 = 0.5 * (x2 - xm1) + 1.5 * (x0 - x1);
            out[i] = (float)((((c3 * f + c2) * f + c1) * f + x0) * outGain);
            rd += step;
        }
        // keep the read position near the write position (no drift)
        if (!want && lungs == 0.0) { running = false; core.init(blend); core.termsEvery = TERMS_EVERY; o_prev = rz = 0; }
    }

    void runBlock() {
        const double dtb = BLK / FS;
        smoothKnobs(dtb); vibStep(dtb);
        if (std::fabs(cur.voice - netVoice) > 1e-5 || std::fabs(cur.folds - netFolds) > 1e-5) {
            mixNet(cur.voice);
            if (cur.folds < 0.0) blend.fp[38] *= (1.0 + cur.folds);   // pressed: the chink closes (fp[38] -> 0)
            if (light) blend.bll = 0.0;
            core.setNet(blend); netVoice = cur.voice; netFolds = cur.folds;
        }
        computeControls(Ablk1, L1, vp1, tth1, Q1, pl1, a01, pg1);
        const int nc = T->ncell;
        const double rdk = lerpv(T->raddir, cur.voice);
        double rg = 0.0;
        if (rdk > 0.0) {   // per block: the lip area changes slowly (the Python computes it per sample)
            double a = std::sqrt(std::max(Ablk1[nc - 1], 1e-4) / kPi);
            double fd = std::min(rdk * 1.41421356 * C / (2.0 * kPi * a), 0.45 * FS);
            rg = std::exp(-2.0 * kPi * fd / FS);
        }
        for (int s = 0; s < BLK; s++) {
            const double t = (s + 1.0) / BLK;
            for (int c = 0; c < nc; c++) area[c] = Ablk0[c] + t * (Ablk1[c] - Ablk0[c]);
            Ctl k; k.A = area.data(); k.Ltot = L0 + t * (L1 - L0); k.vp = vp0 + t * (vp1 - vp0);
            k.tth = tth0 + t * (tth1 - tth0); k.Q = Q0 + t * (Q1 - Q0); k.pl = pl0 + t * (pl1 - pl0);
            k.a0 = a00 + t * (a01 - a00); k.pgs = pg0 + t * (pg1 - pg0);
            k.noise = noiseSample(g1, nf1); k.noise_g = noiseSample(g2, nf2); k.anoise = 0.0;
            double o = core.step(k, n / FS); n++;
            double y = (o - o_prev) * FS; o_prev = o;                 // radiated pressure ~ d/dt of the outflow
            if (rdk > 0.0) { rz = rg * rz + (1.0 - rg) * y; y = rz; }   // the direction filter (V2_RADDIR)
            double acc = y;
            for (int q = 0; q < 4; q++) acc = lp[q].run(acc);
            ring[(size_t)(written & 4095)] = acc; written++;
        }
        Ablk0.swap(Ablk1); L0 = L1; vp0 = vp1; tth0 = tth1; Q0 = Q1; pl0 = pl1; a00 = a01; pg0 = pg1;
    }

    // how fast this computer runs the preview: seconds of work per second of sound (run on a scratch copy, off the
    // audio thread, at load). The device uses the full body below LIGHT_ABOVE, the light one above it.
    static double benchmark(const Tables* t, double sr, bool lightMode, double seconds = 0.5) {
        Preview P; P.light = lightMode; P.setup(t, sr); P.press(true);
        std::vector<float> buf(256);
        auto t0 = std::chrono::steady_clock::now();
        int n = (int)(seconds * sr / 256);
        for (int i = 0; i < n; i++) P.process(buf.data(), 256);
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / (n * 256 / sr);
    }
    static constexpr double LIGHT_ABOVE = 0.75;   // hand-picked: a quarter of one core left for Live and the rest

    // the knobs: from the device (any thread; read once per block)
    // a new press starts on its note (no slide from the last one: auditioning notes); held, notes glide in ~30 ms
    // (called from Max's main thread: the audio thread takes the note at its next block)
    std::atomic<bool> snapNote{false};
    void press(bool on) { if (on && !want) snapNote.store(true); want = on; }
};

inline int Preview::TERMS_EVERY = 16;   // 2026-12-03: -96 dB re the preview refreshed every sample, 1.4 x cheaper
}  // namespace spk

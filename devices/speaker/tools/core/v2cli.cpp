// Run the C++ port (source/core/v2core.h) on a case written by dump_case.py, exactly as the numba kernel steps through
// it (the plan's frames interpolated per sample by the same monotone cubic), and write out[] for comparison.
//     g++ -std=c++17 -O2 -I ../../source/core -o v2cli v2cli.cpp && ./v2cli CASE_DIR
// Writes CASE_DIR/cpp_out.bin, CASE_DIR/cpp_ug.bin; prints the time per second of sound.
#include <chrono>
#include <cstdlib>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "v2core.h"

struct Arr { std::vector<double> f; std::vector<int64_t> i; int rows = 0, cols = 0; };

static std::map<std::string, Arr> load(const std::string& dir) {
    std::map<std::string, Arr> m;
    std::ifstream man(dir + "/manifest.txt");
    std::string name, dt; int r, c;
    while (man >> name >> dt >> r >> c) {
        Arr a; a.rows = r; a.cols = c;
        std::ifstream f(dir + "/" + name + ".bin", std::ios::binary);
        if (dt == "f64") { a.f.resize((size_t)r * c); f.read((char*)a.f.data(), (std::streamsize)(a.f.size() * 8)); }
        else { a.i.resize((size_t)r * c); f.read((char*)a.i.data(), (std::streamsize)(a.i.size() * 8)); }
        m[name] = a;
    }
    return m;
}

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: v2cli CASE_DIR\n"); return 2; }
    std::string dir = argv[1];
    auto A = load(dir);
    std::map<std::string, double> S;
    { std::ifstream f(dir + "/scalars.txt"); std::string k; double v; while (f >> k >> v) S[k] = v; }
    const int N = (int)S["N"]; const double spf = S["spf"];
    spk::Net net;
    net.ncell = (int)S["ncell"]; net.nc = A["cA"].rows; net.ne = A["E"].rows;
    net.cA = A["cA"].f; net.cl = A["cl"].f; net.cper = A["cper"].f; net.Mw = A["Mw"].f; net.Bw = A["Bw"].f; net.Kw = A["Kw"].f;
    net.eL = A["eL"].f; net.eR = A["eR"].f; net.kf = A["kf"].f; net.kb = A["kb"].f; net.kbl = A["kbl"].f;
    net.eaux0.resize(net.ne);
    for (int j = 0; j < net.ne; j++) net.eaux0[j] = A["eaux"].f[(size_t)j * A["eaux"].cols];
    for (auto x : A["cwall"].i) net.cwall.push_back((int)x);
    for (auto x : A["wm"].i) net.wm.push_back((int)x);
    for (auto x : A["E"].i) net.E.push_back((int)x);
    net.kglot = (int)S["kglot"]; net.klip = (int)S["klip"]; net.knos = (int)S["knos"];
    net.fp = A["fp"].f;
    if (A.count("pcx")) net.pcx = A["pcx"].f;
    net.pclo = S["pclo"]; net.pchi = S["pchi"];
    net.jad = S["jad"]; net.jaq = S["jaq"]; net.jlab = S["jlab"]; net.floor_ = S["floor"]; net.bll = S["bll"];
    net.LG0 = S["LG0"]; net.rrk = S["rrk"]; net.glo = S["glo"]; net.wallg = S["wallg"]; net.walld = S["walld"];
    net.gjet = S["gjet"]; net.jtol = S["jtol"];
    net.kin = (int)S["kin"]; net.slit = (int)S["slit"]; net.wrad = (int)S["wrad"]; net.asplp = (int)S["asplp"];
    net.branch = (int)S["branch"]; net.gate = (int)S["gate"]; net.src = (int)S["src"]; net.glim = (int)S["glim"];
    net.radkin = (int)S["radkin"]; net.labfc = (int)S["labfc"]; net.jfrom = (int)S["jfrom"]; net.gfall = S["gfall"];
    net.disp = (int)S["disp"];
    if (std::getenv("V2CLI_NOBLL")) net.bll = 0.0;   // timing experiment only
    if (S["npk"] != 0 || S["kleak"] >= 0 || S["vexp_any"] != 0 || S["tst_none"] != 1 || S["jlabs_none"] != 1) {
        std::fprintf(stderr, "v2cli: case uses a pocket / leak / expansion / ts folds / jlabs: not ported\n"); return 3;
    }
    for (auto x : A["rel_idx"].i) if (x >= 0) { std::fprintf(stderr, "v2cli: case has a release: not ported\n"); return 3; }
    spk::Core core;
    try { core.init(net); } catch (std::exception& e) { std::fprintf(stderr, "%s\n", e.what()); return 3; }

    const Arr &Af = A["Af"], &Am = A["Am"], &Lf = A["Lf"], &Lm = A["Lm"], &vpf = A["vpf"], &vpm = A["vpm"], &teeth = A["teeth"];
    const int nf = Af.rows, ncell = net.ncell, ncol = Af.cols;
    std::vector<double> area(ncell), out(N), ug(N);
    const double* a0s = A["a0s"].f.data(); const double* qs = A["qs"].f.data(); const double* pls = A["pls"].f.data();
    const double* noise = A["noise"].f.data(); const double* anoise = A["anoise"].f.data(); const double* pgs = A["pgs"].f.data();
    const bool teethi = net.fp[49] > 0.0;
    auto t0 = std::chrono::steady_clock::now();
    for (int n = 0; n < N; n++) {
        double fr = n / spf; int i0 = (int)fr;
        if (i0 >= nf - 1) i0 = nf - 2;
        double s = fr - i0; if (s > 1.0) s = 1.0;
        const double s2 = s * s, s3 = s * s * s;
        const double h00 = 2 * s3 - 3 * s2 + 1, h10 = s3 - 2 * s2 + s, h01 = -2 * s3 + 3 * s2, h11 = s3 - s2;
        const double Ltot = h00 * Lf.f[i0] + h10 * Lm.f[i0] + h01 * Lf.f[i0 + 1] + h11 * Lm.f[i0 + 1];
        for (int c = 0; c < ncell; c++)
            area[c] = h00 * Af.f[(size_t)i0 * ncol + c] + h10 * Am.f[(size_t)i0 * ncol + c] + h01 * Af.f[(size_t)(i0 + 1) * ncol + c]
                      + h11 * Am.f[(size_t)(i0 + 1) * ncol + c];
        spk::Ctl k;
        k.A = area.data(); k.Ltot = Ltot;
        k.vp = h00 * vpf.f[i0] + h10 * vpm.f[i0] + h01 * vpf.f[i0 + 1] + h11 * vpm.f[i0 + 1];
        k.a0 = a0s[n]; k.Q = qs[n]; k.pl = pls[n]; k.noise = noise[n]; k.noise_g = noise[(n + N / 2) % N];
        k.anoise = anoise[n]; k.pgs = pgs[n];
        int ti = i0 < teeth.rows - 1 ? i0 : teeth.rows - 1;
        k.tth = teeth.f[ti];
        if (teethi && i0 + 1 < teeth.rows) k.tth = (1.0 - s) * teeth.f[i0] + s * teeth.f[i0 + 1];
        out[n] = core.step(k, n / spk::FS, &ug[n]);
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::printf("v2cli: %d samples (%.2f s of sound) in %.2f s: %.2f x real time\n", N, N / spk::FS, sec, sec / (N / spk::FS));
    std::ofstream(dir + "/cpp_out.bin", std::ios::binary).write((const char*)out.data(), (std::streamsize)(out.size() * 8));
    std::ofstream(dir + "/cpp_ug.bin", std::ios::binary).write((const char*)ug.data(), (std::streamsize)(ug.size() * 8));
    return 0;
}

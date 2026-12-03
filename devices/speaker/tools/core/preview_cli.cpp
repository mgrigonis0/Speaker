// Play the live preview offline: a scripted sequence of knob moves -> a WAV, the time it took, and a steady default
// vowel for comparison with a Python render (tools/core/preview_check.py).
//     g++ -std=c++17 -O3 -fno-math-errno -I ../../source/core -o preview_cli preview_cli.cpp
//     ./preview_cli TABLES out.wav [script]      script: "steady" (3 s of each vowel at defaults) | "tour" (every knob)
//                                                 | "notes VOICE VOWEL" (MIDI 33..72, 1.2 s on + 0.4 s off each)
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "preview.h"

static void wav(const char* path, const std::vector<float>& x, int sr) {
    FILE* f = std::fopen(path, "wb"); int n = (int)x.size(), b = n * 2;
    auto w32 = [&](int v) { std::fwrite(&v, 4, 1, f); }; auto w16 = [&](short v) { std::fwrite(&v, 2, 1, f); };
    std::fwrite("RIFF", 1, 4, f); w32(36 + b); std::fwrite("WAVEfmt ", 1, 8, f); w32(16); w16(1); w16(1); w32(sr);
    w32(sr * 2); w16(2); w16(16); std::fwrite("data", 1, 4, f); w32(b);
    for (float v : x) { float c = v > 1 ? 1 : (v < -1 ? -1 : v); w16((short)(c * 32767)); }
    std::fclose(f);
}

int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: preview_cli TABLES out.wav [steady|tour]\n"); return 2; }
    spk::Tables T; std::string err;
    if (!T.load(argv[1], &err)) { std::fprintf(stderr, "%s\n", err.c_str()); return 3; }
    std::string script = argc > 3 ? argv[3] : "tour";
    std::printf("benchmark: full %.2f x, light %.2f x real time (light above %.2f)\n", spk::Preview::benchmark(&T, 44100, false),
                spk::Preview::benchmark(&T, 44100, true), spk::Preview::LIGHT_ABOVE);
    const int SR = 44100, B = 256;
    if (std::getenv("PREVIEW_TERMS")) spk::Preview::TERMS_EVERY = std::atoi(std::getenv("PREVIEW_TERMS"));
    spk::Preview P; P.light = std::getenv("PREVIEW_LIGHT") != nullptr; P.setup(&T, SR);
    std::vector<float> out; std::vector<float> buf(B);
    auto run = [&](double sec) { int n = (int)(sec * SR / B); for (int i = 0; i < n; i++) { P.process(buf.data(), B); out.insert(out.end(), buf.begin(), buf.end()); } };
    auto t0 = std::chrono::steady_clock::now();
    if (script == "steady0") {                                       // the same, vibrato off
        P.target.vibrato = 0.0; P.cur.vibrato = 0.0;
        for (int w = 0; w < 4; w++) { P.target.vowel = w; P.press(true); run(3.0); P.press(false); run(0.6); }
    } else if (script == "notes") {                                  // pitch: every MIDI note 33..72, 1.2 s each (vibrato off)
        P.target.voice = P.cur.voice = argc > 4 ? std::atof(argv[4]) : 0.0;
        P.target.vowel = argc > 5 ? std::atoi(argv[5]) : 0;
        P.target.vibrato = P.cur.vibrato = 0.0;
        for (int w = 0; w < 4; w++) P.wv[w] = w == P.target.vowel ? 1.0 : 0.0;
        for (int m = 33; m <= 72; m++) { P.target.note = m; P.press(true); run(1.2); P.press(false); run(0.4); }
    } else if (script == "one") {                                    // 1 s of the default ah (profiling)
        P.press(true); run(1.0);
    } else if (script == "jumps") {                                  // octave jumps from silence: 40 <-> 64, 1 s each
        P.target.vibrato = P.cur.vibrato = 0.0;
        for (int k = 0; k < 6; k++) { P.target.note = k % 2 ? 64 : 40; P.press(true); run(1.0); P.press(false); run(0.6); }
    } else if (script == "loud") {                                   // the peak at each corner of the knobs (level setting)
        double ref = 0;
        for (double v : {-0.5, 0.0, 0.5}) for (double b : {5.7, 12.0}) for (double fo : {-1.0, 0.0, 1.0}) for (int w = 0; w < 4; w++)
        for (double nt : {40.0, 52.0, 64.0}) for (double j : {0.0, 1.0}) {
            if (v == -0.5 && nt > 64) continue;
            P.target.voice = v; P.target.breath = b; P.target.folds = fo; P.target.vowel = w; P.target.note = nt; P.target.jaw = j;
            size_t a = out.size(); P.press(true); run(0.8); P.press(false); run(0.5);
            double pk = 0; for (size_t i = a; i < out.size(); i++) pk = std::max(pk, (double)std::fabs(out[i]));
            if (v == 0.0 && b == 5.7 && fo == 0.0 && w == 0 && nt == 52.0 && j == 0.0) ref = pk;
            std::printf("loud voice %+.1f breath %4.1f folds %+.0f vowel %d note %.0f jaw %.0f peak %.4g\n", v, b, fo, w, nt, j, pk);
        }
        std::printf("loud ref (defaults, ah, 52) %.4g\n", ref);
    } else if (script == "steady") {
        for (int w = 0; w < 4; w++) { P.target.vowel = w; P.press(true); run(3.0); P.press(false); run(0.6); }
    } else {
        P.press(true); run(1.5);                                         // ah at the defaults
        for (int i = 0; i <= 40; i++) { P.target.voice = -0.5 + i / 40.0; run(0.05); }   // voice deep -> high
        P.target.voice = 0.0; run(0.5);
        for (int w : {1, 2, 3, 0}) { P.target.vowel = w; run(0.7); }    // eh ee oo ah
        for (int i = 0; i <= 40; i++) { P.target.larynx = 1.6 * i / 40.0; run(0.05); }   // larynx high -> low
        P.target.larynx = 0.8; run(0.4);
        for (int i = 0; i <= 40; i++) { P.target.jaw = i / 40.0; run(0.05); }  P.target.jaw = 0.0; run(0.4);
        for (int i = 0; i <= 40; i++) { P.target.breath = 2.0 + 10.0 * i / 40.0; run(0.05); } P.target.breath = 5.7; run(0.4);
        for (int i = 0; i <= 40; i++) { P.target.folds = -1.0 + 2.0 * i / 40.0; run(0.05); } P.target.folds = 0.0; run(0.4);
        for (int i = 0; i <= 40; i++) { P.target.vibrato = 60.0 * i / 40.0; run(0.05); } P.target.vibrato = 18.0; run(0.4);
        P.press(false); run(0.6);
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    double peak = 0; for (float v : out) peak = std::max(peak, (double)std::fabs(v));
    std::printf("preview_cli: %.2f s of sound in %.2f s (%.2f x real time), peak %.3g\n", out.size() / (double)SR, sec,
                sec / (out.size() / (double)SR), peak);
    if (peak > 0) for (auto& v : out) v = (float)(v / peak * 0.89);           // as the renders (voice.py)
    wav(argv[2], out, SR);
    return 0;
}

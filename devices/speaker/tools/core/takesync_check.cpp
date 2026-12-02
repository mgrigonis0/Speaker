// Offline check of source/core/takesync.h: a beat ramp like Live's (plugphasor~) at 120 and 87 bpm, with "sync"
// messages arriving late and jittery (5..60 ms, 25 a second), a jump back (a loop) and a jump forward (the playhead
// moved): the position must equal the true one to the sample once a message has come.
//   c++ -std=c++17 -O2 -I source/core tools/core/takesync_check.cpp -o /tmp/takesync_check && /tmp/takesync_check
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <random>

#include "takesync.h"

static int run(double bpm, double sr) {
    spk::TakeSync s;
    std::mt19937 rng(7);
    std::uniform_real_distribution<double> lat(0.005, 0.060);
    const double spb = 60.0 / bpm;
    double beat = -3.25;                      // the true position in beats into the take (starts before the take)
    double worst = 0.0; long unknown = 0, n = 0;
    double nextMsg = 0.0; double pendT = -1, pendV = 0;
    const long N = (long)(sr * 30);
    for (long i = 0; i < N; i++) {
        const double t = i / sr;
        if (i == (long)(sr * 10)) beat -= 8.0;          // a loop: back 8 beats
        if (i == (long)(sr * 20)) beat += 13.37;        // the playhead moved forward
        double ramp = beat - std::floor(beat);
        // a message: the position read now, delivered after a latency
        if (t >= nextMsg && pendT < 0) { pendV = beat; pendT = t + lat(rng); nextMsg = t + 0.04; }
        if (pendT >= 0 && t >= pendT) { s.told.store(pendV); pendT = -1; }
        const double got = s.step(ramp);
        if (std::isnan(got)) unknown++;
        else if (i % 7 == 0 || i < 100) {
            const double e = std::fabs(got - beat);
            // right after a jump, until the next message, the position may be off by whole beats: count those apart
            if (e > worst && e < 0.5) worst = e;
            if (e >= 0.5) n++;
        }
        beat += 1.0 / (spb * sr);
    }
    std::printf("%5.1f bpm: worst %.2e beats; samples before the first message %ld; checked samples off by a beat %ld\n",
                bpm, worst, unknown, n);
    return worst < 1e-9 && unknown < sr * 0.1 && n < sr * 0.15 / 7 ? 0 : 1;
}

int main() {
    int bad = run(120.0, 44100.0) + run(87.0, 48000.0) + run(174.0, 96000.0);
    std::printf(bad ? "takesync: FAILED\n" : "takesync: all checks passed\n");
    return bad;
}

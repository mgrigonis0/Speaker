// Speaker: where in the take we are while Live plays (2026-12-03, synced playback). Header-only C++17, no allocation.
// Live's beat comes into speaker~ as a signal: [plugphasor~], a ramp from 0 to 1 once per beat, exact to the sample.
// Which beat it is comes as a message a few times a second from speaker.live.js ("sync <beats into the take>", read
// from the Live API: late by up to tens of milliseconds, but a beat is 250+ ms long), so the whole beats are taken
// from the message and the fraction from the ramp: the position is exact to the sample. A ramp that falls by more
// than half a beat is the next beat; one that rises by more than half is a jump back (a loop, the playhead moved).
#pragma once
#include <atomic>
#include <cmath>

namespace spk {

struct TakeSync {
    std::atomic<double> told{NAN};   // the last "sync" message's beats (main thread), taken by the audio thread
    std::atomic<bool> on{false};     // the Sync switch is on and Live plays the clip's music (speaker.live.js)
    double whole = 0.0;              // the whole beats of the position (audio thread)
    double last = -1.0;              // the ramp's last value (-1: none yet)
    bool known = false;              // whole beats known (a message has come since the start)

    void reset() { last = -1.0; known = false; told.store(NAN); }

    // per sample: the ramp's value -> the position in beats into the take (NAN: not known yet)
    inline double step(double ramp) {
        if (last >= 0.0) {
            if (ramp < last - 0.5) whole += 1.0;          // the next beat
            else if (ramp > last + 0.5) whole -= 1.0;     // back over a beat line
        }
        last = ramp;
        const double m = told.exchange(NAN);
        if (!std::isnan(m)) { whole = std::round(m - ramp); known = true; }
        return known ? whole + ramp : NAN;
    }
};

}  // namespace spk

// speaker~: the Max wrapper of Speaker's live preview and take player (one object per device). Thin: the sound is in
// source/core/preview.h (the body's physics, v2core.h, verified against the Python) and the takes come from the render
// program (speaker-render, run by speaker.node.js). Pshaper's pshaper~, adapted.
//
// Argument: the device prefix ("speaker~ ---spk"; only used in the Max window line).
// Inlet 0, messages (from the Live parameters through [prepend <name>], and from the panel):
//   voice <-0.5..0.5>  larynx <cm 0..1.6>  jaw <cm 0..1>  breath <cmH2O 2..12>  folds <-1..1>  vibrato <cents 0..60>
//   tongue <-1..1> (no effect on a held vowel: consonants only)  vowel <0 ah | 1 eh | 2 ee | 3 oo>  note <midi>
//   press <0|1>   a knob held (the preview sings) / let go (it fades)
//   gain <dB>     the preview's level (default 0 dB); the take is not affected
//   status        send mode (and take) again
//   take <path>   load a rendered take (16-bit PCM .wav)        play / stop   audition it from its start
//   takesync <0|1>  the Sync switch      taketempo <bpm>  the take's tempo (its beats -> its seconds)
//   syncplay <0|1>  Live plays the clip's music now      sync <beats into the take>  where (speaker.live.js)
// Inlet 0, signal: Live's beat ramp ([plugphasor~]): with Sync on, while Live plays, the take sounds at the place
// Live is at, to the sample (source/core/takesync.h); the Play button's own playback is for when Live is stopped.
// Outlets: 0 left, 1 right (signal), 2 info for the panel:
//   mode full|light <x real time>   the load-time benchmark's choice (preview.h LIGHT_ABOVE)
//   take <seconds> | take none      playpos <seconds> (10 a second while playing)      error <text>
// Threads: the audio thread runs Preview::process and the take's playback (no allocation, no locks). The knobs are
// plain doubles read once per 64-sample block. A take is decoded on the main thread into a new buffer and swapped in
// through an atomic pointer; the old one is freed on the main thread at the next load or when the object goes.
// The tables (preview_tables.txt, next to the device) are found on Max's search path and read at load; the benchmark
// runs once, deferred (half a second on the main thread, before any sound is asked for).
#include "ext.h"
#include "ext_obex.h"
#include "ext_path.h"
#include "z_dsp.h"

#include "../../core/preview.h"
#include "../../core/takesync.h"
#include "../../core/version.h"

#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>

using namespace spk;

struct Take { std::vector<float> x; double sr = 44100.0; };

struct t_speaker {
    t_pxobject ob;
    Tables* tables;
    Preview* pv;
    std::atomic<Take*> take;
    Take* old;                       // the previous take, freed on the main thread
    std::atomic<bool> playing;
    std::atomic<double> pgain;       // the preview's level (the Gain knob, linear); the take plays as rendered
    TakeSync sync;                   // the take in time with Live (Sync on)
    std::atomic<bool> syncSwitch;    // the Sync switch
    std::atomic<double> takeTempo;   // the take's tempo (bpm)
    double pos;                      // the take's read position (its own samples)
    double hostSR;
    bool ready;
    void* infoOut;
    void* posClock;
    t_symbol* prefix;
};

static t_class* s_class = nullptr;
// the default ah peaks at about -18 dBFS: a strong breath on a high note is up to +20 dB louder (preview_cli loud),
// and the soft limit below keeps even that, with Gain at +18 dB, from clipping (user, 2026-12-02: "it kept clipping")
constexpr double PREVIEW_GAIN = 9.5e-8;
static inline double softLimit(double y) {                // linear up to 0.7, then bends smoothly to 1.0 at most
    const double a = std::fabs(y);
    if (a <= 0.7) return y;
    const double z = 0.7 + 0.3 * std::tanh((a - 0.7) / 0.3);
    return y < 0 ? -z : z;
}
static bool s_mode_light = false; static double s_mode_x = -1.0;

static void spk_info(t_speaker* x, const char* what, double v) {
    t_atom a; atom_setfloat(&a, v);
    outlet_anything(x->infoOut, gensym(what), 1, &a);
}

static void spk_error(t_speaker* x, const char* text) {
    t_atom a; atom_setsym(&a, gensym(text));
    outlet_anything(x->infoOut, gensym("error"), 1, &a);
    object_error((t_object*)x, "%s", text);
}

// main thread, deferred after load: the tables and the benchmark
static void spk_load(t_speaker* x, t_symbol*, long, t_atom*) {
    char name[MAX_FILENAME_CHARS]; std::snprintf(name, sizeof name, "%s", "preview_tables.txt");
    short path = 0; t_fourcc type = 0;
    if (locatefile_extended(name, &path, &type, nullptr, 0)) { spk_error(x, "preview_tables.txt not found next to the device"); return; }
    char full[MAX_PATH_CHARS];
    if (path_toabsolutesystempath(path, name, full)) { spk_error(x, "preview_tables.txt: no path"); return; }
    std::string err;
    Tables* t = new Tables();
    if (!t->load(full, &err)) { delete t; spk_error(x, ("preview tables: " + err).c_str()); return; }
    x->tables = t;
    const double full_x = Preview::benchmark(t, 44100.0, false, 0.4);
    const bool light = full_x > Preview::LIGHT_ABOVE;
    x->pv = new Preview();
    x->pv->light = light;
    x->pv->outGain = PREVIEW_GAIN;
    x->pv->setup(t, x->hostSR > 0 ? x->hostSR : 44100.0);
    x->ready = true;
    t_atom a[2]; atom_setsym(a, gensym(light ? "light" : "full")); atom_setfloat(a + 1, full_x);
    outlet_anything(x->infoOut, gensym("mode"), 2, a);
    s_mode_light = light; s_mode_x = full_x;
    post("speaker~ %s: the live preview runs at %.2f x real time here: %s", VERSION, full_x, light ? "light (no boundary layer)" : "full body");
}

// a 16-bit PCM .wav (mono or stereo, taken as mono) -> a Take
static Take* readWav(const char* path, std::string& err) {
    FILE* f = std::fopen(path, "rb");
    if (!f) { err = "cannot open the take"; return nullptr; }
    char id[4]; uint32_t sz = 0; uint16_t fmt = 0, ch = 0, bits = 0; uint32_t sr = 0;
    std::vector<int16_t> data; bool gotFmt = false;
    if (std::fread(id, 1, 4, f) != 4 || std::memcmp(id, "RIFF", 4)) { std::fclose(f); err = "not a .wav"; return nullptr; }
    std::fread(&sz, 4, 1, f); std::fread(id, 1, 4, f);
    while (std::fread(id, 1, 4, f) == 4 && std::fread(&sz, 4, 1, f) == 1) {
        if (!std::memcmp(id, "fmt ", 4)) {
            std::vector<char> b(sz); std::fread(b.data(), 1, sz, f);
            std::memcpy(&fmt, &b[0], 2); std::memcpy(&ch, &b[2], 2); std::memcpy(&sr, &b[4], 4); std::memcpy(&bits, &b[14], 2);
            gotFmt = true;
        } else if (!std::memcmp(id, "data", 4)) {
            data.resize(sz / 2); std::fread(data.data(), 2, data.size(), f);
        } else std::fseek(f, sz + (sz & 1), SEEK_CUR);
    }
    std::fclose(f);
    if (!gotFmt || fmt != 1 || bits != 16 || ch < 1 || data.empty()) { err = "the take is not 16-bit PCM"; return nullptr; }
    Take* t = new Take(); t->sr = sr;
    t->x.resize(data.size() / ch);
    for (size_t i = 0; i < t->x.size(); i++) t->x[i] = data[i * ch] / 32768.0f;
    return t;
}

static void spk_poll(t_speaker* x) {
    if (x->playing.load()) {
        Take* t = x->take.load();
        if (t) spk_info(x, "playpos", x->pos / t->sr);
        clock_fdelay(x->posClock, 100.);
    } else spk_info(x, "playpos", -1.0);
}

static double firstNumber(long argc, t_atom* argv) { return argc > 0 ? atom_getfloat(argv) : 0.0; }

static void spk_anything(t_speaker* x, t_symbol* s, long argc, t_atom* argv) {
    const char* n = s->s_name;
    if (!std::strcmp(n, "take")) {
        if (argc < 1 || atom_gettype(argv) != A_SYM) { spk_error(x, "take: a path"); return; }
        std::string err;
        Take* t = readWav(atom_getsym(argv)->s_name, err);
        if (!t) { spk_error(x, err.c_str()); return; }
        x->playing.store(false);
        delete x->old;                                   // the one before the current is surely unused now
        x->old = x->take.exchange(t);
        spk_info(x, "take", t->x.size() / t->sr);
        return;
    }
    if (!std::strcmp(n, "status")) {                      // again for the panel (it may have loaded after speaker~)
        if (s_mode_x >= 0) {
            t_atom a[2]; atom_setsym(a, gensym(s_mode_light ? "light" : "full")); atom_setfloat(a + 1, s_mode_x);
            outlet_anything(x->infoOut, gensym("mode"), 2, a);
        }
        Take* t = x->take.load();
        if (t) spk_info(x, "take", t->x.size() / t->sr);
        return;
    }
    if (!std::strcmp(n, "play")) {
        if (!x->take.load()) { spk_info(x, "take", 0.0); return; }
        x->pos = 0.0; x->playing.store(true); clock_fdelay(x->posClock, 0.); return;
    }
    if (!std::strcmp(n, "stop")) { x->playing.store(false); return; }
    const double v = firstNumber(argc, argv);
    if (!std::isfinite(v)) return;
    if (!std::strcmp(n, "gain")) { x->pgain.store(std::pow(10.0, std::fmax(-70.0, std::fmin(12.0, v)) / 20.0)); return; }
    if (!std::strcmp(n, "takesync")) { x->syncSwitch.store(v > 0.5); return; }
    if (!std::strcmp(n, "taketempo")) { if (v > 0) x->takeTempo.store(v); return; }
    if (!std::strcmp(n, "syncplay")) { x->sync.on.store(v > 0.5); return; }
    if (!std::strcmp(n, "sync")) { x->sync.told.store(v); return; }
    if (!x->pv) return;
    Knobs& k = x->pv->target;
    if (!std::strcmp(n, "voice")) k.voice = v;
    else if (!std::strcmp(n, "larynx")) k.larynx = v;
    else if (!std::strcmp(n, "jaw")) k.jaw = v;
    else if (!std::strcmp(n, "breath")) k.breath = v;
    else if (!std::strcmp(n, "folds")) k.folds = v;
    else if (!std::strcmp(n, "vibrato")) k.vibrato = v;
    else if (!std::strcmp(n, "note")) k.note = v;
    else if (!std::strcmp(n, "vowel")) k.vowel = (int)std::lround(v) & 3;
    else if (!std::strcmp(n, "press")) x->pv->press(v > 0.5);
    else if (!std::strcmp(n, "tongue")) {}                // consonants only: no effect on the held vowel
    else object_warn((t_object*)x, "doesn't understand \"%s\"", n);
}

static void spk_int(t_speaker*, long) {}
static void spk_float(t_speaker*, double) {}

static void spk_perform64(t_speaker* x, t_object*, double** ins, long numins, double** outs, long numouts, long n, long, void*) {
    if (numouts < 2) return;
    double* L = outs[0]; double* R = outs[1];
    const double* ramp = numins > 0 ? ins[0] : nullptr;
    float buf[4096];
    long done = 0;
    while (done < n) {
        const long m = (n - done) < 4096 ? (n - done) : 4096;
        if (x->ready && x->pv) x->pv->process(buf, (int)m);
        else for (long i = 0; i < m; i++) buf[i] = 0.0f;
        const double g = x->pgain.load();
        Take* t = x->take.load();
        const bool synced = t && ramp && x->syncSwitch.load() && x->sync.on.load();
        const bool play = !synced && x->playing.load() && t;
        const double step = t ? t->sr / x->hostSR : 0.0;
        const double secPerBeat = 60.0 / x->takeTempo.load();
        if (!synced && x->sync.known) x->sync.reset();    // Live stopped: the next start waits for a message
        for (long i = 0; i < m; i++) {
            double y = softLimit(buf[i] * g);
            if (synced) {
                const double b = x->sync.step(ramp[done + i]);
                if (!std::isnan(b)) {
                    const double p = b * secPerBeat * t->sr;
                    if (p >= 0.0) {
                        const size_t k = (size_t)p;
                        if (k + 1 < t->x.size()) y += t->x[k] + (p - (double)k) * (t->x[k + 1] - t->x[k]);
                    }
                }
            } else if (play) {
                const size_t k = (size_t)x->pos;
                if (k + 1 < t->x.size()) {
                    const double f = x->pos - (double)k;
                    y += t->x[k] + f * (t->x[k + 1] - t->x[k]);
                    x->pos += step;
                } else x->playing.store(false);
            }
            L[done + i] = y; R[done + i] = y;
        }
        done += m;
    }
}

static void spk_dsp64(t_speaker* x, t_object* dsp64, short*, double samplerate, long, long) {
    x->hostSR = samplerate;
    if (x->ready && x->pv) x->pv->setup(x->tables, samplerate);   // the resampler for this rate (allocates: not in perform)
    object_method(dsp64, gensym("dsp_add64"), x, spk_perform64, 0, NULL);
}

static void spk_assist(t_speaker*, void*, long m, long a, char* s) {
    if (m == ASSIST_INLET) std::snprintf(s, 256, "%s", "(signal) Live's beat ramp (plugphasor~); the knobs, press, take <path>, play, stop, sync");
    else {
        const char* t[3] = {"(signal) Left out", "(signal) Right out", "info for the panel (mode, take, playpos, error)"};
        std::snprintf(s, 256, "%s", t[a < 0 ? 0 : (a > 2 ? 2 : a)]);
    }
}

static void* spk_new(t_symbol*, long argc, t_atom* argv) {
    t_speaker* x = (t_speaker*)object_alloc(s_class);
    if (!x) return nullptr;
    dsp_setup((t_pxobject*)x, 1);                        // Live's beat ramp (plugphasor~)
    x->infoOut = outlet_new((t_object*)x, NULL);
    outlet_new((t_object*)x, "signal");
    outlet_new((t_object*)x, "signal");
    x->tables = nullptr; x->pv = nullptr; x->old = nullptr;
    new (&x->take) std::atomic<Take*>(nullptr);
    new (&x->playing) std::atomic<bool>(false);
    new (&x->pgain) std::atomic<double>(1.0);
    new (&x->sync) TakeSync();
    new (&x->syncSwitch) std::atomic<bool>(false);
    new (&x->takeTempo) std::atomic<double>(120.0);
    x->pos = 0.0; x->hostSR = sys_getsr(); x->ready = false;
    x->prefix = gensym("spk");
    if (argc > 0 && atom_gettype(argv) == A_SYM) x->prefix = atom_getsym(argv);
    x->posClock = clock_new(x, (method)spk_poll);
    defer_low(x, (method)spk_load, nullptr, 0, nullptr);
    post("speaker~ %s loading (device %s)", VERSION, x->prefix->s_name);
    return x;
}

static void spk_free(t_speaker* x) {
    dsp_free((t_pxobject*)x);
    clock_unset(x->posClock);
    object_free(x->posClock);
    delete x->pv; delete x->tables;
    delete x->take.load(); delete x->old;
}

void ext_main(void*) {
    t_class* c = class_new("speaker~", (method)spk_new, (method)spk_free, (long)sizeof(t_speaker), 0L, A_GIMME, 0);
    class_addmethod(c, (method)spk_dsp64, "dsp64", A_CANT, 0);
    class_addmethod(c, (method)spk_assist, "assist", A_CANT, 0);
    class_addmethod(c, (method)spk_int, "int", A_LONG, 0);
    class_addmethod(c, (method)spk_float, "float", A_FLOAT, 0);
    class_addmethod(c, (method)spk_anything, "anything", A_GIMME, 0);
    class_dspinit(c);
    class_register(CLASS_BOX, c);
    s_class = c;
}

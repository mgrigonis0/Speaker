"""The device's one way in (2026-12-02, prototype 1): a job file -> a sung .wav. The Max device (node.script) runs this
inside the bundled Python next to Live; here it runs the same way, so a render on the Mac and one in this workspace
are the same code path.

    python3 render_job.py job.json out.wav
    python3 render_job.py --selftest out.wav          (CI: one known line, prints the time it took)
    python3 render_job.py --syllables lyrics.txt      (the device's count: one JSON line, fast: no physics loaded)

job.json:
    {"text": "Give me the moon",
     "notes": [[50, 0.35], [50, 0.35], [52, 0.35], [53, 1.0]],     # [midi, seconds] per syllable; omit = default tune
     "midi": 50,                                                   # only used when "notes" is omitted
     "settings": {"V2_VOICE": 0.22}}                               # SPEAKER_* / V2_* overrides of body.json

A whole clip (the device, 12-02): {"phrases": [{"text": "...", "t0": beat of its first note (s from the clip's
start), "notes": [[midi, seconds], ...]}, ...], "settings": {...}}: each phrase is sung by itself and placed so its
first beat lands on t0 (the planner's lead-in, the breath and the first consonant, goes before it), then all are mixed
into one take. A sidecar out.wav.json says where the take starts re the clip ("start": s, negative = before it).

Output: 16-bit mono .wav at the model's rate, peak-normalised to -1 dB (as voice.py, what the user has been hearing).
Progress lines on stdout start with "speaker:" so the device can show them; the last line is
"speaker: done <path> <audio seconds> <render seconds>" or "speaker: error <message>"."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "2026-12-04a"
SELFTEST = {"text": "Give me the moon", "notes": [[50, 0.35], [50, 0.35], [50, 0.35], [50, 0.35]]}


def say(*a):
    print("speaker:", *a, flush=True)


def apply_settings(settings):
    """overrides go into the environment before the model is imported (cfg / v2 / score read them at import);
    anything that is not a model switch is refused, so a job file cannot set arbitrary environment variables"""
    for k, v in (settings or {}).items():
        if not k.startswith(("SPEAKER_", "V2_")):
            raise ValueError("not a model setting: %s" % k)
        os.environ[k] = str(v)


def check_notes(notes):
    out = []
    for n in notes:
        m, d = float(n[0]), float(n[1])
        if not (20 <= m <= 100 and 0.03 <= d <= 30):
            raise ValueError("note out of range: %r" % (n,))
        out.append((m, d))
    return out


def syllables(path):
    """the device's syllable count: per lyric line, its words, each with its dictionary syllables and a split of the
    written word for display (letters cut before each vowel group's onset consonant; the count is the dictionary's)"""
    import re
    sys.path.insert(0, HERE)
    import lyrics as LY
    lines = [l.strip() for l in open(path, encoding="utf-8").read().splitlines()]
    res = []
    for line in lines:
        if not line:
            continue
        words = []
        for t in LY._tokens(line):
            try:
                n = len(LY.syllabify(LY.pron(t)))
                ok = True
            except Exception:
                n, ok = 0, False
            m_ = re.match(r"^\[(.+)\]$", t)
            if m_ and LY._is_respell(m_.group(1)):           # [dee-jay]: the user's own syllables are the split
                words.append({"w": m_.group(1), "n": n, "known": ok, "split": m_.group(1)})
                continue
            w = re.sub(r"\[.*\]|\{.*\}", "", t)
            groups = [m.start() for m in re.finditer(r"[aeiouy]+", w.lower())]
            if ok and len(groups) == n and n > 1:
                cuts = []
                for g in groups[1:]:
                    c = g - 1 if g - 1 > 0 and w[g - 1].lower() not in "aeiouy" else g
                    cuts.append(c)
                parts, prev = [], 0
                for c in cuts:
                    parts.append(w[prev:c]); prev = c
                parts.append(w[prev:])
                split = "-".join(parts)
            else:
                split = w
            words.append({"w": w, "n": n, "known": ok, "split": split})
        res.append({"line": line, "n": sum(x["n"] for x in words), "words": words})
    print(json.dumps({"lines": res}), flush=True)


def render(job, out):
    t0 = time.time()
    apply_settings(job.get("settings"))
    sys.path.insert(0, HERE)
    import numpy as np
    from scipy.io import wavfile
    import cfg  # noqa: F401  (body.json's defaults, under the job's overrides)
    import lyrics as LY
    import voice
    if job.get("phrases"):
        return render_phrases(job, out, t0, np, wavfile, LY, voice)
    text = str(job["text"]).strip()
    if not text:
        raise ValueError("no lyrics")
    nsyl = len(LY.default_notes(text))
    if job.get("notes"):
        notes = check_notes(job["notes"])
        if len(notes) != nsyl:
            raise ValueError("%d syllables in the lyrics but %d notes" % (nsyl, len(notes)))
    else:
        notes = LY.default_notes(text, job.get("midi", LY.DEFAULT_MIDI))
    say("singing", repr(text), "%d syllables, %.2f s" % (nsyl, sum(d for m, d in notes)))
    y, sr, art, M = voice.sing(text, notes)
    y = np.nan_to_num(np.asarray(y, float))
    y = y / (np.abs(y).max() + 1e-9) * 0.89
    tmp = out + ".part"
    wavfile.write(tmp, int(sr), (y * 32767).astype(np.int16))
    os.replace(tmp, out)   # the device only ever sees a whole file
    say("done", out, "%.2f" % (len(y) / sr), "%.1f" % (time.time() - t0))


def sing_phrase(text, notes):
    """one phrase, alone (also in a worker process): -> (lead-in before the first beat in s, sound, rate)"""
    sys.path.insert(0, HERE)
    import numpy as np
    import cfg  # noqa: F401
    import voice
    y, sr, art, M = voice.sing(text, notes)
    return float(art["notes"][0][1]) - notes[0][1], np.nan_to_num(np.asarray(y, float)), sr


def workers(n_phrases):
    """phrases are sung side by side, one per processor core (SPEAKER_WORKERS caps it; 1 = one after another)"""
    cap = int(os.environ.get("SPEAKER_WORKERS", "0") or 0)
    n = os.cpu_count() or 1
    if cap > 0:
        n = min(n, cap)
    return max(1, min(n, n_phrases))


def render_phrases(job, out, t_start, np, wavfile, LY, voice):
    """a whole clip: each phrase sung alone, its first beat placed at its t0, all mixed into one take. The phrases are
    independent (each its own breath, its own ear), so they are sung side by side on the processor's cores; the take
    is the same sample for sample as singing them one after another."""
    ph = job["phrases"]
    todo = []
    for k, p in enumerate(ph):
        text = str(p["text"]).strip()
        notes = check_notes(p["notes"])
        nsyl = len(LY.default_notes(text))
        if len(notes) != nsyl:
            raise ValueError("line %d: %d syllables but %d notes" % (k + 1, nsyl, len(notes)))
        todo.append((text, notes))
    nw = workers(len(todo))
    res = [None] * len(todo)
    say("phrase", 0, "of", len(ph), "on %d core%s" % (nw, "" if nw == 1 else "s"))
    if nw == 1:
        for k, (text, notes) in enumerate(todo):
            res[k] = sing_phrase(text, notes)
            say("phrase", k + 1, "of", len(ph), "sung")
    else:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=nw, mp_context=mp.get_context("spawn")) as ex:
            fut = {ex.submit(sing_phrase, t, n): k for k, (t, n) in enumerate(todo)}
            done = 0
            for f in as_completed(fut):
                res[fut[f]] = f.result()
                done += 1
                say("phrase", done, "of", len(ph), "sung")
    takes, sr = [], None
    for k, p in enumerate(ph):
        lead, y, sr = res[k]
        takes.append((float(p["t0"]) - lead, y))
    start = min(0.0, min(t for t, _ in takes))              # the take starts at the clip's start (or earlier: a lead-in)
    end = max(t + len(y) / sr for t, y in takes)
    bars = 0
    tempo = float(job.get("tempo") or 0.0)
    if tempo > 0:
        # Live plays a short file it is given as a loop of 1, 2, 4, 8 or 16 bars of 4/4 and sets its tempo from that
        # (Live 11 manual, "Audio Clips, Tempo, and Warping"): the take is made exactly that long at the clip's tempo,
        # and starts on a bar line (the clip's start, or whole bars before it when the first breath comes earlier),
        # so Live's guess is the clip's own tempo and the take plays as sung (user 2026-12-02: "make the device fix the
        # tempo"). Longer takes: whole bars.
        bar = 4 * 60.0 / tempo
        if start < 0:
            start = -np.ceil(-start / bar - 1e-9) * bar
        need = (end - start) / bar
        bars = 1
        while bars < need - 1e-9 and bars < 16:
            bars *= 2
        if bars < need - 1e-9:
            bars = int(np.ceil(need - 1e-9))
        end = start + bars * bar
    mix = np.zeros(int(round((end - start) * sr)) if bars else int(np.ceil((end - start) * sr)) + 1)
    for t, y in takes:
        i = int(round((t - start) * sr)); y = y[:max(0, len(mix) - i)]; mix[i:i + len(y)] += y
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
    tmp = out + ".part"
    wavfile.write(tmp, int(sr), (mix * 32767).astype(np.int16))
    os.replace(tmp, out)
    with open(out + ".json", "w") as f:
        json.dump({"start": start, "seconds": len(mix) / sr, "bars": bars, "tempo": tempo, "phrases": len(ph),
                   "version": VERSION}, f)
    say("done", out, "%.2f" % (len(mix) / sr), "%.1f" % (time.time() - t_start))


def main(argv):
    say("render_job", VERSION)
    try:
        if len(argv) == 3 and argv[1] == "--syllables":
            syllables(argv[2])
            return 0
        if len(argv) == 3 and argv[1] == "--selftest":
            render(dict(SELFTEST), argv[2])
        elif len(argv) == 3:
            with open(argv[1]) as f:
                job = json.load(f)
            render(job, argv[2])
        else:
            raise ValueError("usage: render_job.py job.json out.wav | --selftest out.wav")
    except Exception as e:   # one readable line for the device; the traceback for us
        import traceback
        traceback.print_exc()
        say("error", str(e).replace("\n", " "))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

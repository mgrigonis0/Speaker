"""The device's one way in (2026-12-02, prototype 1): a job file -> a sung .wav. The Max device (node.script) runs this
inside the bundled Python next to Live; here it runs the same way, so a render on the Mac and one in this workspace
are the same code path.

    python3 render_job.py job.json out.wav
    python3 render_job.py --selftest out.wav          (CI: one known line, prints the time it took)

job.json:
    {"text": "Give me the moon",
     "notes": [[50, 0.35], [50, 0.35], [52, 0.35], [53, 1.0]],     # [midi, seconds] per syllable; omit = default tune
     "midi": 50,                                                   # only used when "notes" is omitted
     "settings": {"V2_VOICE": 0.22}}                               # SPEAKER_* / V2_* overrides of body.json

Output: 16-bit mono .wav at the model's rate, peak-normalised to -1 dB (as voice.py, what the user has been hearing).
Progress lines on stdout start with "speaker:" so the device can show them; the last line is
"speaker: done <path> <audio seconds> <render seconds>" or "speaker: error <message>"."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "2026-12-02a"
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


def render(job, out):
    t0 = time.time()
    apply_settings(job.get("settings"))
    sys.path.insert(0, HERE)
    import numpy as np
    from scipy.io import wavfile
    import cfg  # noqa: F401  (body.json's defaults, under the job's overrides)
    import lyrics as LY
    import voice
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


def main(argv):
    say("render_job", VERSION)
    try:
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

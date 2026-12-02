#!/usr/bin/env python3
"""Check a built bundle (prototype 1, 2026-12-02): copy it to a fresh folder away from the repository, render the
self-test line with its launcher twice (the first run compiles numba's code, the second uses the cache), and compare the
sound with a reference .wav rendered by the workspace (same pins) when one is given.

    python3 check_bundle.py BUNDLE_DIR [REFERENCE.wav]

Prints the bundle's size, the two render times and the difference to the reference; fails when the render fails, the
output is not finite / silent, or the difference to the reference is above -60 dB of the signal (the same samples are
expected; a tiny libm difference between Mac and Linux is reported, not hidden)."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from scipy.io import wavfile


def size_mb(d):
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs) / 1e6


def main():
    src, ref = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    print("bundle size %.0f MB" % size_mb(src), flush=True)
    work = tempfile.mkdtemp(prefix="speaker-check-")
    dst = os.path.join(work, "Speaker")
    shutil.copytree(src, dst, symlinks=True)
    times, outs = [], []
    for i in range(2):
        out = os.path.join(work, "self%d.wav" % i)
        t = time.time()
        r = subprocess.run([os.path.join(dst, "speaker-render"), "--selftest", out], cwd=work,
                           capture_output=True, text=True, env=dict({"PATH": "/usr/bin:/bin", "HOME": work, "TMPDIR": work},
                                    **({"SPEAKER_CORE": os.environ["SPEAKER_CORE"]} if os.environ.get("SPEAKER_CORE") else {})))
        times.append(time.time() - t)
        print(r.stdout.strip(), flush=True)
        if r.returncode != 0 or not os.path.exists(out):
            print(r.stderr[-4000:], flush=True)
            sys.exit("render %d failed" % i)
        outs.append(out)
    print("render 1 (compiles) %.1f s, render 2 (cached) %.1f s" % tuple(times), flush=True)
    sr, y = wavfile.read(outs[1])
    y = y.astype(float)
    assert np.isfinite(y).all() and np.abs(y).max() > 1000, "silent or broken output"
    _, y0 = wavfile.read(outs[0])
    assert np.array_equal(y0, y.astype(np.int16)), "the cached render differs from the first"
    if ref:
        _, x = wavfile.read(ref)
        x = x.astype(float)
        if len(x) != len(y):
            sys.exit("length differs from the reference: %d vs %d" % (len(y), len(x)))
        d = y - x
        db = 20 * np.log10(np.sqrt((d ** 2).mean()) / np.sqrt((x ** 2).mean()) + 1e-12)
        print("vs reference: identical samples %.4f, max diff %d of 32767, diff %.1f dB re signal"
              % ((d == 0).mean(), np.abs(d).max(), db), flush=True)
        if db > -60:
            sys.exit("the bundle sings differently from the workspace")
    shutil.copy2(outs[1], os.path.join(os.path.dirname(os.path.abspath(src)), "selftest.wav"))
    print("bundle ok", flush=True)


if __name__ == "__main__":
    main()

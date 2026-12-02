#!/usr/bin/env python3
"""Compare the C++ port's output with numba's on a dumped case: fails above LIMIT dB (difference re the signal, RMS).
    python3 compare.py CASE_DIR [LIMIT_DB]          (default -200: rounding only; a wrong branch shows as > -60)"""
import sys

import numpy as np

d = sys.argv[1].rstrip("/") + "/"
lim = float(sys.argv[2]) if len(sys.argv) > 2 else -200.0
a = np.fromfile(d + "ref_out.bin")
b = np.fromfile(d + "cpp_out.bin")
assert len(a) == len(b), (len(a), len(b))
assert np.isfinite(b).all(), "the port's output is not finite"
dd = a - b
db = 20 * np.log10(np.sqrt((dd ** 2).mean()) / np.sqrt((a ** 2).mean()) + 1e-300)
print("C++ vs numba: identical samples %.4f, difference %.1f dB re the signal (limit %.0f)" % ((a == b).mean(), db, lim))
sys.exit(0 if db <= lim else 1)

"""S2z: is the vowel-change 'underlayer' the moving-wall flow (Maeda continuity term) being stepwise constant per
10 ms chunk? Same-pitch vowel change /a/ -> /e/ (D3) with the term as is vs switched off (patched copy of
simulate_bcm_chunk). Also checks the radiated sound for a 100 Hz (chunk-rate) component during the change.
Usage (from prototype/): python3 s2z_wallflow_test.py [off]"""
import sys, inspect, textwrap, json; sys.path.insert(0, '.')
import numpy as np
from numba import njit
import phys_glottis as G, singer as S
from s2z_change_split import measure, FS


def patched(expr):
    src = textwrap.dedent(inspect.getsource(G.simulate_bcm_chunk.py_func))
    src = '\n'.join(l for l in src.split('\n') if not l.lstrip().startswith('@'))
    old = '        dVdt = (A_end - A0) * dx / (n * dt)'
    assert src.count(old) == 1
    src = src.replace(old, '        dVdt = ' + expr, 1)
    ns = dict(G.__dict__); exec(compile(src, 'chunk_patch', 'exec'), ns)
    return njit(cache=False)(ns['simulate_bcm_chunk'])


def chunk_rate_db(y, a, b):
    seg = y[int(a * FS):int(b * FS)]; X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / FS)
    return float(10 * np.log10(X[np.abs(fr - 100) < 5].sum() / X[(fr > 80) & (fr < 1000)].sum()))


if __name__ == '__main__':
    R = {}
    for name, expr in (('as_is', None), ('wallflow_off', '0.0 * (A_end - A0) * dx')):
        if expr: G.simulate_bcm_chunk = patched(expr)
        y, log = S.sing([(50, 1.0, 'aa'), (50, 1.0, 'ey')], P0=5.7)
        m = measure(y); m['100Hz_change_dB'] = round(chunk_rate_db(y, 0.88, 1.12), 1); m['100Hz_note_dB'] = round(chunk_rate_db(y, 1.3, 1.6), 1)
        R[name] = m; print(name, m, flush=True)
        S.save(y, f'/tmp/wall_{name}.wav')
    json.dump(R, open('../renders/s2z_wallflow_test.json', 'w'), indent=1)

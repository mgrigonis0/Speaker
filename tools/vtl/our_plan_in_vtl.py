"""Split test (2026-11-07, user-approved): OUR movement plan driving VocalTractLab's physics.

Our score (`score.build`) gives, per 10 ms chunk, the open area of every tract cell (glottis -> lips), the velum port,
the glottal adduction (1 voiced .. 0.35 voiceless) and the incisor distance from the lip end. This feeds them, every
5 ms, to VocalTractLab's time-domain tube synthesis (`vtlSynthesisAddTube`, JD3 speaker file only for the parts we do
not pass: trachea, nose, sinuses). Its glottis: VTL's own triangular model, between its 'modal' and
'voiceless-fricative' shapes by our adduction; F0 from our notes; lung pressure ours (5.7 cmH2O).
So the movements (and English targets) are ours; the acoustics, folds, noise sources and closures are VTL's.
VocalTractLab is GPL: used here only as a reference outside the Speaker code; nothing is copied into Speaker.

Usage: python3 our_plan_in_vtl.py LINE [opts]   (LINE: row | sells | moon)
  opts (VTL parts on/off, default all as VTL ships): --no-noise --no-turb --no-walls
  -> devices/speaker/renders/vtlplan_<LINE><suffix>.wav / .mp3
"""
import os, sys, ctypes as C, subprocess, wave
import numpy as np

VTL = os.environ.get('VTL_DIR', '/home/claude/ref/vtl')
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PROTO = os.path.join(REPO, 'devices', 'speaker', 'prototype')
REN = os.path.join(REPO, 'devices', 'speaker', 'renders')
sys.path.insert(0, os.path.join(PROTO, 'archive')); sys.path.insert(0, PROTO)
import singer as S, lyrics as LY, score as SC, scorecard as K   # noqa: E402

A_MIN = 1e-4          # cm^2, our numerical floor for a closed cell (R5); VTL treats it as closed
FRAME = 220           # samples per 5 ms at 44.1 kHz


def main():
    name = sys.argv[1]
    noise = '--no-noise' not in sys.argv; turb = '--no-turb' not in sys.argv; walls = '--no-walls' not in sys.argv
    suffix = ('' if noise else '_nonoise') + ('' if turb else '_noturb') + ('' if walls else '_nowalls')
    suffix += os.environ.get('VTLPLAN_TAG', '')   # e.g. _hw for a plan variant (env switches of score.py)
    text, notes = K.LINES[name]
    art = SC.build(LY.parse(text, notes), S.CPS)
    ao = np.asarray(art['aopen'], float); lens = np.asarray(art['lens'], float)
    vp = np.asarray(art['vp'], float); addu = np.asarray(art['addu'], float); teeth = np.asarray(art['teeth'], float)
    nchunk = ao.shape[0]; tch = np.arange(nchunk) / S.CPS
    # F0 per chunk from the notes
    f0 = np.zeros(nchunk); t0 = 0.0
    for midi, d in art['notes']:
        f0[(tch >= t0) & (tch < t0 + d)] = 440.0 * 2 ** ((midi - 69) / 12.0); t0 += d
    f0[f0 == 0] = 440.0 * 2 ** ((art['notes'][-1][0] - 69) / 12.0)

    L = C.CDLL(os.path.join(VTL, 'lib', 'libVocalTractLabApi.so'))
    assert L.vtlInitialize(os.path.join(VTL, 'resources', 'JD3.speaker').encode()) == 0
    sr = C.c_int(); nts = C.c_int(); nvt = C.c_int(); ngl = C.c_int(); a1 = C.c_int(); a2 = C.c_int()
    L.vtlGetConstants(C.byref(sr), C.byref(nts), C.byref(nvt), C.byref(ngl), C.byref(a1), C.byref(a2))
    nt, ng = nts.value, ngl.value
    L.vtlTdsSetOptions(C.c_bool(noise), C.c_bool(turb), C.c_bool(walls), C.c_bool(False), C.c_bool(True),
                       C.c_bool(True), C.c_bool(False))
    gm = (C.c_double * ng)(); gv = (C.c_double * ng)()
    L.vtlGetGlottisParams(b'modal', gm); L.vtlGetGlottisParams(b'voiceless-fricative', gv)
    gm = np.array(gm); gv = np.array(gv)

    T = nchunk / S.CPS; nfr = int(T / (FRAME / 44100.0))
    tf = np.arange(nfr + 1) * FRAME / 44100.0
    ci = np.clip(tf * S.CPS, 0, nchunk - 1)
    def lerp(x):
        i0 = np.floor(ci).astype(int); i1 = np.minimum(i0 + 1, nchunk - 1); w = ci - i0
        return x[i0] * (1 - w)[(...,) + (None,) * (x.ndim - 1)] + x[i1] * w[(...,) + (None,) * (x.ndim - 1)]
    aof, lf, vpf, adf, thf, f0f = lerp(ao), lerp(lens), lerp(vp), lerp(addu), lerp(teeth), lerp(f0)

    L.vtlSynthesisReset()
    out = []
    for k in range(nfr + 1):
        # our cells (glottis -> lips, equal length) resampled to VTL's nt equal sections
        n = aof.shape[1]; xs = (np.arange(n) + 0.5) / n; xt = (np.arange(nt) + 0.5) / nt
        area = np.maximum(np.interp(xt, xs, aof[k]), A_MIN)
        length = np.full(nt, lf[k] / nt)
        inc = lf[k] - thf[k]
        pos = (np.arange(nt) + 0.5) * lf[k] / nt
        artic = np.where(pos > inc, 3, np.where(pos > inc - lf[k] / nt, 2, 1)).astype(np.int32)
        w = np.clip((1.0 - adf[k]) / 0.65, 0.0, 1.0)
        g = gm * (1 - w) + gv * w
        g[0] = f0f[k]; g[1] = 5.7 * 980.665   # dPa (1 cmH2O = 98.0665 Pa = 980.665 dPa)
        buf = (C.c_double * FRAME)()
        r = L.vtlSynthesisAddTube(0 if k == 0 else FRAME, buf, (C.c_double * nt)(*length), (C.c_double * nt)(*area),
                                  (C.c_int * nt)(*artic), C.c_double(inc), C.c_double(float(vpf[k])),
                                  C.c_double(1.0), (C.c_double * ng)(*g))
        assert r == 0, r
        if k: out.append(np.array(buf))
    y = np.concatenate(out); y = y / (np.abs(y).max() + 1e-12) * 0.8
    fn = os.path.join(REN, 'vtlplan_%s%s' % (name, suffix))
    with wave.open(fn + '.wav', 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(44100)
        wv.writeframes((y * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', fn + '.wav', '-b:a', '160k', fn + '.mp3'], check=True)
    print(fn + '.mp3', '%.2f s' % (len(y) / 44100.0))


if __name__ == '__main__':
    main()

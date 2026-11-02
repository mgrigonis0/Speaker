"""Render a VocalTractLab segment file to wav via the C API (yardstick only; GPL tool, not part of Speaker).
usage: python3 -I vtl_render.py <lib.so> <speaker> <in.seg> <out.wav>"""
import ctypes, sys, os
lib_path, speaker, seg, wav = sys.argv[1:5]
lib = ctypes.cdll.LoadLibrary(lib_path)
print('init', lib.vtlInitialize(speaker.encode()))
ver = ctypes.create_string_buffer(64); lib.vtlGetVersion(ver); print('version', ver.value.decode())
ges = os.path.splitext(wav)[0] + '.ges'
print('seg->ges', lib.vtlSegmentSequenceToGesturalScore(seg.encode(), ges.encode(), False))
n = ctypes.c_int(0)
audio = (ctypes.c_double * (44100 * 30))()
print('ges->wav', lib.vtlGesturalScoreToAudio(ges.encode(), wav.encode(), audio, ctypes.byref(n), False))
print('samples', n.value)
lib.vtlClose()

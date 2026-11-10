"""R32 (2026-11-08): render the moon line with the default plan and one physics switch changed (set by env before the
call). Usage (prototype/): SPEAKER_...=... python3 r32_ablate.py TAG  -> ../renders/r32_TAG_moon.wav / .mp3"""
import os, sys, subprocess, numpy as np, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scorecard as SCD, singer as S, lyrics as LY, score as SC
tag = sys.argv[1]
text, notes = SCD.LINES['moon']
art = SC.build(LY.parse(text, notes), S.CPS)
y, log = S.sing(None, P0=5.7, art=art)
y = np.asarray(y, float); y = y / (np.max(np.abs(y)) + 1e-12) * 0.89
out = os.path.join(HERE, '..', 'renders', 'r32_%s_moon' % tag)
with wave.open(out + '.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out + '.wav', '-b:a', '160k', out + '.mp3'])
print('wrote', out)

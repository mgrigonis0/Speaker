"""wd1: Whisper small.en on every line, ours (prototype/asr.py's meter). python3 words.py [WAV ...] -> words.json"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL, devlines as DL; DL.LINES.update(DL.CHECK); sys.path.insert(0, NL.PROTO)
import asr
D = '/home/claude/data/wd1/'; R = {}
T = dict({**NL.LINES, **DL.LINES}, row='row row row your boat gently down the stream')
for f in sorted(sys.argv[1:] or glob.glob(D + '*.wav')):
    sex, k = os.path.basename(f)[:-4].split('_')[:2]; h = asr.transcribe(f); R[os.path.basename(f)[:-4]] = dict(acc=round(float(asr.accuracy(T[k], h)), 3), heard=h, sung=T[k])
    print('%-12s %5.2f  %-46s | %s' % (os.path.basename(f)[:-4], asr.accuracy(T[k], h), T[k], h), flush=True)
json.dump(R, open(os.path.join(HERE, 'words.json'), 'w'), indent=1)

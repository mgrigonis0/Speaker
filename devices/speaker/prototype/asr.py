"""Intelligibility meter: Whisper (openai/whisper-small.en, Hugging Face) transcribes a wav; word accuracy against the
lyric. Not a perceptual truth (an ASR has a language model: it guesses words from context), but a broad, repeatable
check of whether the words are recoverable from the sound. python3 asr.py WAV [WAV ...]"""
import os, sys, re
import numpy as np
_P = None
def pipe():
    global _P
    if _P is None:
        from transformers import pipeline
        import torch; torch.set_num_threads(2)
        _P = pipeline('automatic-speech-recognition', model=os.environ.get('ASR_MODEL', 'openai/whisper-small.en'), device='cpu')
    return _P
def load(fn):
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    sr, x = wavfile.read(fn); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    x = resample_poly(x, 16000, sr) if sr != 16000 else x
    return (x / (np.abs(x).max() + 1e-9) * 0.9).astype(np.float32)
def transcribe(fn):
    return pipe()({'raw': load(fn), 'sampling_rate': 16000}, generate_kwargs=dict(num_beams=1))['text'].strip()
def words(s): return re.sub(r"[^a-z' ]", ' ', s.lower()).split()
def accuracy(ref, hyp):
    """word accuracy = 1 - WER (Levenshtein on words)"""
    r, h = words(ref), words(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int); d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return 1 - d[-1, -1] / max(len(r), 1)
if __name__ == '__main__':
    for fn in sys.argv[1:]: print(os.path.basename(fn), '->', transcribe(fn))

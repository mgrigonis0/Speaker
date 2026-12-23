"""wd1: a listener-trained rater of how good a SINGING clip sounds (CALMOS on WavLM-large, trained on SingMOS, MIT). Own small loader: the
published weights only, none of their code. python3 mos.py FILE.. -> one score (1 to 5) per file; import: rate(files)."""
import os, sys, numpy as np, torch, scipy.signal as ss, soundfile as sf
from safetensors.torch import load_file
from transformers import WavLMModel, WavLMConfig
M = os.environ.get('MOS_DIR', '/home/claude/data/m'); torch.set_num_threads(int(os.environ.get('MOS_THREADS', '4')))
_m = None
def _load():
    global _m
    if _m is None:
        b = WavLMModel.from_pretrained(M + '/wavlm').eval(); s = load_file(M + '/mos/model.safetensors'); _m = b, s
    return _m
def rate1(f, seg=None):
    b, s = _load(); x, sr = sf.read(f)
    if x.ndim > 1: x = x.mean(1)
    if seg: x = x[int(seg[0] * sr):int(seg[1] * sr)]
    g = np.gcd(sr, 16000); x = ss.resample_poly(x, 16000 // g, sr // g); x = (x - x.mean()) / (x.std() + 1e-7)
    with torch.inference_mode():
        H = b(torch.tensor(x[None], dtype=torch.float32), output_hidden_states=True).hidden_states; P = []
        for i, h in enumerate(H):
            k = 'layer_adapters.%d.adapter.' % i; z = h[0] @ s[k + '0.weight'].T + s[k + '0.bias']
            z = torch.relu(torch.nn.functional.layer_norm(z, (z.shape[-1],), s[k + '1.weight'], s[k + '1.bias'])); P.append((z @ s[k + '3.weight'].T + s[k + '3.bias']).mean(0))
        z = torch.stack(P).mean(0); z = torch.relu(s['mlp.layers.0.weight'] @ z + s['mlp.layers.0.bias']); return float(s['mlp.layers.3.weight'] @ z + s['mlp.layers.3.bias'])
def rate(fs): return [rate1(f) for f in fs]
if __name__ == '__main__':
    for f in sys.argv[1:]: print('%.3f  %s' % (rate1(f), '/'.join(f.split('/')[-2:])), flush=True)

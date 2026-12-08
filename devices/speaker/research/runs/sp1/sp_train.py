"""sp1 stage D: two small networks, one for both sexes, each speaker a learned 16-number embedding (so the model need not
average voices while it learns; at synthesis the voice is the mean embedding of all men, or of all women: an average
man / woman, nobody in particular).
- duration: phones -> log frames (a 2-layer bidirectional GRU over the phone sequence)
- acoustic: frames -> spectral envelope, log f0, voiced, aperiodicity (a residual stack of dilated 1-D convolutions;
  context about +-0.6 s), trained on random 3 s crops
    python3 -I sp_train.py dur|ac [MINUTES]  -> /home/claude/data/sp/dur.pt, ac.pt"""
import os, sys, pickle, time, math
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as Fn
torch.set_num_threads(int(os.environ.get('SP_THREADS', '2'))); torch.manual_seed(0); np.random.seed(0)
D = pickle.load(open('/home/claude/data/sp/train.pkl', 'rb'))
NP = len(D['PH']); NS = len(D['spk']); NF = D['U'][0]['pf'].shape[1]; NY = D['U'][0]['y'].shape[1]
MU = torch.tensor(D['mu']); SD = torch.tensor(D['sd'])
DROP = float(os.environ.get('SP_DROP', '0.0')); WD = float(os.environ.get('SP_WD', '1e-4')); CH = int(os.environ.get('SP_CH', '256'))
VAL = set(u['id'] for i, u in enumerate(D['U']) if i % 25 == 0)


class PhoneIn(nn.Module):
    def __init__(s, E=32, SE=16):
        super().__init__(); s.pe = nn.Embedding(NP, E); s.se = nn.Embedding(NS, SE); s.out = 5 * E + NF + SE
    def forward(s, ctx, pf, spk_e):
        B, N, _ = ctx.shape
        return torch.cat([s.pe(ctx).reshape(B, N, -1), pf, spk_e[:, None, :].expand(B, N, -1)], -1)


class Dur(nn.Module):
    def __init__(s, H=128):
        super().__init__(); s.inp = PhoneIn(); s.rnn = nn.GRU(s.inp.out, H, 2, batch_first=True, bidirectional=True); s.o = nn.Linear(2 * H, 1)
    def forward(s, ctx, pf, spk_e):
        h, _ = s.rnn(s.inp(ctx, pf, spk_e)); return s.o(h)[..., 0]


class Res(nn.Module):
    def __init__(s, C, d):
        super().__init__(); s.c1 = nn.Conv1d(C, C, 5, padding=2 * d, dilation=d); s.c2 = nn.Conv1d(C, C, 1); s.dr = nn.Dropout(DROP)
    def forward(s, x):
        return x + s.c2(s.dr(Fn.gelu(s.c1(Fn.gelu(x)))))


class Ac(nn.Module):
    def __init__(s, C=None):
        C = C or CH
        super().__init__(); s.inp = PhoneIn(); s.i = nn.Conv1d(s.inp.out + 4, C, 1)
        s.b = nn.Sequential(*[Res(C, d) for d in (1, 2, 4, 8, 16, 1, 2, 4, 8, 16)]); s.o = nn.Conv1d(C, NY, 1)
    def forward(s, ctx, pf, idx, pos, spk_e):
        ph = s.inp(ctx, pf, spk_e)                                  # B, Nphones, F
        fr = torch.gather(ph, 1, idx[..., None].expand(-1, -1, ph.shape[-1]))
        x = torch.cat([fr, pos], -1).transpose(1, 2)
        return s.o(s.b(s.i(x))).transpose(1, 2)                     # B, T, NY (normalised; col 61 = voiced logit)


def spk_vec(model, spk):
    return model.inp.se(spk)


def batch_dur(us):
    N = max(len(u['dur']) for u in us); B = len(us)
    ctx = torch.zeros(B, N, 5, dtype=torch.long); pf = torch.zeros(B, N, NF); y = torch.zeros(B, N); m = torch.zeros(B, N)
    for i, u in enumerate(us):
        n = len(u['dur']); ctx[i, :n] = torch.tensor(u['ctx']); pf[i, :n] = torch.tensor(u['pf']); y[i, :n] = torch.log(torch.tensor(u['dur'])); m[i, :n] = 1
        m[i, 0] = 0; m[i, n - 1] = 0                                # the leading / trailing silences are not durations
    return ctx, pf, torch.tensor([u['spk'] for u in us]), y, m


def batch_ac(us, T=600):
    B = len(us); ctx_l, pf_l, idx_l, pos_l, y_l = [], [], [], [], []
    for u in us:
        n = len(u['idx']); a = np.random.randint(0, max(1, n - T)); b = min(n, a + T)
        p0, p1 = u['idx'][a], u['idx'][b - 1] + 1
        ctx_l.append(u['ctx'][p0:p1]); pf_l.append(u['pf'][p0:p1]); idx_l.append(u['idx'][a:b] - p0); pos_l.append(u['pos'][a:b]); y_l.append(u['y'][a:b])
    N = max(len(c) for c in ctx_l); L = max(len(i) for i in idx_l)
    ctx = torch.zeros(B, N, 5, dtype=torch.long); pf = torch.zeros(B, N, NF); idx = torch.zeros(B, L, dtype=torch.long); pos = torch.zeros(B, L, 4)
    y = torch.zeros(B, L, NY); m = torch.zeros(B, L)
    for i in range(B):
        ctx[i, :len(ctx_l[i])] = torch.tensor(ctx_l[i]); pf[i, :len(pf_l[i])] = torch.tensor(pf_l[i]); l = len(idx_l[i])
        idx[i, :l] = torch.tensor(idx_l[i]); pos[i, :l] = torch.tensor(pos_l[i]); y[i, :l] = (torch.tensor(y_l[i]) - MU) / SD; m[i, :l] = 1
    return ctx, pf, idx, pos, torch.tensor([u['spk'] for u in us]), y, m


def ac_loss(out, y, m):
    v = y[..., 61]; mm = m[..., None]
    l_mgc = (((out[..., :60] - y[..., :60]) ** 2) * mm).sum() / (mm.sum() * 60)
    l_f0 = (((out[..., 60] - y[..., 60]) ** 2) * m).sum() / m.sum()
    l_v = (Fn.binary_cross_entropy_with_logits(out[..., 61], v, reduction='none') * m).sum() / m.sum()
    l_ap = (((out[..., 62:] - y[..., 62:]) ** 2) * mm).sum() / (mm.sum() * (NY - 62))
    return l_mgc + l_f0 + 0.5 * l_v + 0.5 * l_ap, (l_mgc.item(), l_f0.item(), l_v.item(), l_ap.item())


def train(kind, minutes):
    tr = [u for u in D['U'] if u['id'] not in VAL]; va = [u for u in D['U'] if u['id'] in VAL]
    model = Dur() if kind == 'dur' else Ac()
    if os.environ.get('SP_RESUME'): model.load_state_dict(torch.load('/home/claude/data/sp/%s.pt' % kind))
    opt = torch.optim.AdamW(model.parameters(), 1e-3, weight_decay=WD)
    t0 = time.time(); step = 0; best = 1e9; f_out = '/home/claude/data/sp/%s%s.pt' % (kind, os.environ.get('SP_TAG', ''))
    total = minutes * 60
    while time.time() - t0 < total:
        frac = (time.time() - t0) / total
        for g in opt.param_groups: g['lr'] = 1e-3 * 0.5 * (1 + math.cos(math.pi * min(frac, 1)))
        us = [tr[i] for i in np.random.randint(0, len(tr), 16 if kind == 'ac' else 32)]
        model.train()
        if kind == 'dur':
            ctx, pf, spk, y, m = batch_dur(us); out = model(ctx, pf, spk_vec(model, spk)); loss = (((out - y) ** 2) * m).sum() / m.sum(); parts = ()
        else:
            ctx, pf, idx, pos, spk, y, m = batch_ac(us); out = model(ctx, pf, idx, pos, spk_vec(model, spk)); loss, parts = ac_loss(out, y, m)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); step += 1
        if step % 200 == 0:
            model.eval(); vl = []
            with torch.no_grad():
                for k in range(0, min(len(va), 64), 16):
                    us = va[k:k + 16]
                    if kind == 'dur':
                        ctx, pf, spk, y, m = batch_dur(us); out = model(ctx, pf, spk_vec(model, spk)); vl.append((((out - y) ** 2) * m).sum().item() / m.sum().item())
                    else:
                        np.random.seed(k); ctx, pf, idx, pos, spk, y, m = batch_ac(us); out = model(ctx, pf, idx, pos, spk_vec(model, spk)); vl.append(ac_loss(out, y, m)[1])
            if kind == 'ac':
                vp = np.mean(np.array(vl), 0); v = float(vp[0] + 0.5 * vp[3] + 0.5 * vp[2] + 0.5 * vp[1]); parts = tuple(parts) + ('| val parts',) + tuple(vp)
            else:
                v = float(np.mean(vl))
            print('%s step %d  %.0f min  train %.4f %s  val %.4f' % (kind, step, (time.time() - t0) / 60, loss.item(), ' '.join(p if isinstance(p, str) else '%.3f' % p for p in parts), v), flush=True)
            if v < best: best = v; torch.save(model.state_dict(), f_out)


if __name__ == '__main__':
    train(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 60)

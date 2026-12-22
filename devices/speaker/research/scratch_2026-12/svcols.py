import sys, io, urllib.request, pyarrow.parquet as pq, collections
B = "https://huggingface.co/datasets/Amphion/SingVERSE/resolve/main/data/train-%05d-of-00026.parquet"
class HF(io.RawIOBase):
    def __init__(s, u):
        s.u = u; r = urllib.request.urlopen(urllib.request.Request(u, method='HEAD')); s.n = int(r.headers['Content-Length']); s.p = 0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0):
        s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
    def readinto(s, b):
        if s.p >= s.n: return 0
        e = min(s.n, s.p + len(b)) - 1
        d = urllib.request.urlopen(urllib.request.Request(s.u, headers={'Range': 'bytes=%d-%d' % (s.p, e)})).read()
        b[:len(d)] = d; s.p += len(d); return len(d)
c = collections.Counter()
for k in range(26):
    f = pq.ParquetFile(io.BufferedReader(HF(B % k), 1 << 20))
    t = f.read(columns=['singer', 'song', 'scenario', 'device'])
    for s, g, sc in zip(t['singer'].to_pylist(), t['song'].to_pylist(), t['scenario'].to_pylist()): c[(s, g, sc in ('Concert', 'Concert Hall'))] += 1
by = collections.defaultdict(set)
for (s, g, conc), n in c.items(): by[(s, conc)].add(g)
for (s, conc), gs in sorted(by.items()): print(s, 'CONCERT' if conc else 'student', sorted(gs))

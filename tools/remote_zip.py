"""Read members of a remote zip via HTTP range requests (no full download)."""
import io, sys, time, zipfile, urllib.request
class HTTPFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url; self.pos = 0
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req) as r:
            self.size = int(r.headers['Content-Length'])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        req = urllib.request.Request(self.url, headers={'Range': f'bytes={self.pos}-{end}'})
        for k in range(6):                         # the host answers 500 now and then (2026-11-10): retry with a pause
            try:
                with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
                break
            except Exception:
                if k == 5: raise
                time.sleep(2 * (k + 1))
        self.pos += len(data); return data
def open_zip(url):
    return zipfile.ZipFile(io.BufferedReader(HTTPFile(url), buffer_size=1 << 20))
if __name__ == '__main__':
    z = open_zip(sys.argv[1])
    for i in z.infolist(): print(i.file_size, i.filename)

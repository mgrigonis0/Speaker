"""M18 QA: every man's vcv1 mean image with the mapped measurement lines (lips red, front green, back blue, port yellow,
pharynx magenta, chin cyan, velum-surface orange). Checked by eye before measuring: each line must sit on its structure.
Usage (prototype/): python3 m18_qa_sheet.py OUT_PREFIX [sub ...]"""
import sys, numpy as np, cv2, warnings
warnings.filterwarnings('ignore')
import m18_rtmri_edges as E
COL = dict(lips=(0, 0, 255), front=(0, 220, 0), back=(255, 80, 0), port=(0, 230, 230), phar=(255, 0, 255))


def panel(s, z=5, r0=10, r1=78, c0=8, c1=76):
    m = E.vcv1_mean(s); lo, hi = np.percentile(m, 1), np.percentile(m, 99.5)
    a = np.clip(255 * (m - lo) / (hi - lo), 0, 255).astype(np.uint8)
    a = cv2.cvtColor(cv2.resize(a, (84 * z, 84 * z), interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
    P = lambda p: tuple(int(v) for v in (E.tf(s, p)[::-1] * z))
    for k, c in COL.items():
        fan = E.LINES[k] if k != 'phar' else [x for f in E.LINES['phar'] for x in f]
        for p0, p1, ref in fan:
            cv2.line(a, P(p0), P(p1), c, 1); cv2.circle(a, P(ref), 1, (255, 255, 255), -1)
    for c in E.CHIN:
        cv2.line(a, P((E.CHIN_R[0], c)), P((E.CHIN_R[1], c)), (255, 255, 0), 1)
    for c in E.VEL_COLS:
        cv2.line(a, P((E.VEL_R[0], c)), P((E.VEL_R[1], c)), (0, 140, 255), 1)
    (q0, w0), (q1, w1) = E.PATCH['larynx']; cv2.rectangle(a, P((q0, w0)), P((q1, w1)), (200, 200, 200), 1)
    a = a[r0 * z:r1 * z, c0 * z:c1 * z].copy(); cv2.putText(a, s, (4, 16), 0, 0.5, (255, 255, 255), 1); return a


if __name__ == '__main__':
    out = sys.argv[1]; subs = sys.argv[2:] or sorted(E.REG); ims = [panel(s) for s in subs]
    per = 6
    for k in range(0, len(ims), per * 2):
        grp = ims[k:k + per * 2]; grp += [np.zeros_like(ims[0])] * (per * 2 - len(grp))
        cv2.imwrite('%s_%02d.png' % (out, k // (per * 2)), np.vstack([np.hstack(grp[:per]), np.hstack(grp[per:])]))

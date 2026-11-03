"""Side-by-side harness: our render vs real singers, per consonant and per word (HANDOFF "Next step" 1; CONVENTIONS
"ears before numbers": every audible change gets a spectrogram comparison with real singers before anything is called
in range).

1. Per consonant: our render's tokens are measured by the SAME code as the real ones (m4_consonant_reference.measure_array)
   and set against the men's sung reference (renders/m4_consonant_reference.json): median vs the singers' inter-quartile
   range, per measure, per phone. A number inside the range never counts if the spectrogram looks worse.
2. Per phone: mean spectrum (dB re the neighbouring vowel) ours vs men vs women (renders/m4_consonant_spectra.npz).
3. Per word: spectrograms of our line and of real VocalSet men singing the same line, cropped by word. Real word times
   come from Whisper word timestamps (no phone labels exist for VocalSet); ours from the score.

Usage (from prototype/): python3 spectro_compare.py [--tag geo] [--no-render]
  --no-render reuses renders/harness_<tag>.json + .wav from the last render.
Writes ../renders/harness_<tag>_compare.json and ../research/fig/harness_<tag>_{phones,line,words}.png.

Measurement conventions (display / token choices, none is a model constant):
  * our token = [start - tin/2, end + tout/2] of the score's consonant event: the half-way point of the articulator move,
    where a labeller would put the boundary (a zero-hold /r/ has no extent otherwise).
  * our vowel reference = from the end of the syllable's onset to the start of the next consonant, per note.
  * spectrograms: 10 ms Hann window, 2 ms hop, pre-emphasis 0.97, 70 dB range, 0-10 kHz (wideband: shows bursts and
    formant moves).
  * word crop margin 50 ms; our word starts 150 ms before its note (its onset consonants; hand-picked display margin).
"""
import os, sys, json, glob, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m4_consonant_reference as M4

REN = os.path.join(HERE, '..', 'renders')
FIG = os.path.join(HERE, '..', 'research', 'fig')
REF_WORDS = 'row row row your boat gently down the stream'.split()
NOTE_OF_WORD = [[0], [1], [2], [3], [4], [5, 6], [7], [8], [9]]      # "gent-ly" is two notes
CMEAS = ['dur', 'lev', 'min', 'hf', 'centroid', 'peak_hf', 'voiced', 'hfpeakpos', 'rise']
PRE = 0.15


# ------------------------------------------------------------------ ours
def render_ours(tag):
    import judge, score as SC
    wav, cents, art = judge.render('harness_' + tag, SC.build)
    meta = dict(notes=[list(n) for n in art['notes']], events=[[k, ph, float(a), float(b), p] for k, ph, a, b, p in art['events']],
                cents=cents, wav=os.path.basename(wav))
    json.dump(meta, open(os.path.join(REN, 'harness_%s.json' % tag), 'w'), indent=1)
    return wav, meta


def ours_seq(meta):
    """label-like sequence (t0, t1, phone) for our render: consonant tokens + one vowel interval per note."""
    import score as SC
    notes = meta['notes']; ts = np.r_[0.0, np.cumsum([d for m, d in notes])]
    cons = []
    for k, ph, a, b, p in meta['events']:
        tin, tout = SC.trans(p)
        cons.append((a - 0.5 * tin, b + 0.5 * tout, p.lower()))
    cons.sort()
    vow = []
    for i in range(len(notes)):
        onset_end = max([c[1] for c in cons if c[0] < ts[i] + 0.02 and c[1] < ts[i] + 0.3] + [ts[i]])
        nxt = [c[0] for c in cons if ts[i] + 0.02 < c[0] < ts[i + 1]]
        vow.append((onset_end, min(nxt + [ts[i + 1]]), 'aa'))
    return sorted(cons + vow), ts


def measure_ours(wav, meta):
    sr, x = M4.read_wav(wav)
    seq, ts = ours_seq(meta)
    recs, _ = M4.measure_array(x, sr, seq, 'ours', 'sung', check_align=False)
    return recs, x, sr, ts


def compare(recs, ref):
    out = {}
    for ph in M4.PHONES:
        r = [x for x in recs if x['ph'] == ph]
        if not r:
            continue
        e = ref['male'].get('%s|all|sung' % ph) if ref else None
        row = dict(n=len(r))
        for k in CMEAS:
            v = float(np.nanmedian([x[k] for x in r]))
            q = e[k] if e else None
            row[k] = dict(ours=round(v, 3), ref=q, inside=bool(q is not None and q['p25'] <= v <= q['p75']))
        out[ph] = row
    return out


def print_compare(cmp):
    print('\n%-4s %2s | %s' % ('ph', 'n', '  '.join('%-9s' % k for k in CMEAS)) + '    (* = outside the men\'s sung IQR)')
    for ph, r in cmp.items():
        cells = []
        for k in CMEAS:
            c = r[k]
            fmt = '%.0f' if k in ('centroid', 'peak_hf') else '%.2f'
            cells.append('%-9s' % ((fmt % c['ours']) + ('' if c['inside'] or c['ref'] is None else '*')))
        print('%-4s %2d | %s' % (ph, r['n'], '  '.join(cells)))
    tot = [c['inside'] for r in cmp.values() for k, c in r.items() if k in CMEAS and c['ref'] is not None]
    if tot:
        print('inside the IQR: %d / %d measures' % (sum(tot), len(tot)))


# ------------------------------------------------------------------ figures
def spec(x, sr, fmax=10000):
    from scipy.signal import spectrogram
    x = np.append(x[0], x[1:] - 0.97 * x[:-1])
    f, t, S = spectrogram(x, sr, window='hann', nperseg=int(0.010 * sr), noverlap=int(0.008 * sr), nfft=1024, mode='psd')
    m = f <= fmax
    D = 10 * np.log10(S[m] + 1e-20); D -= D.max()
    return f[m], t, np.clip(D, -70, 0)


def fig_phones(recs, tag):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    sp = np.load(os.path.join(REN, 'm4_consonant_spectra.npz'))
    fr = (np.arange(M4.NSP) + 0.5) * 86.13
    fig, ax = plt.subplots(4, 6, figsize=(16, 9), sharex=True)
    for a, ph in zip(ax.ravel(), M4.PHONES):
        for g, c in (('male', 'tab:blue'), ('female', 'tab:red')):
            k = '%s|%s|sung' % (g, ph)
            if k in sp.files:
                a.plot(fr / 1000, sp[k], c, lw=1, label='%s sung (n=%d)' % (g, int(sp[k + '|n'])))
        o = [r['_spec'] for r in recs if r['ph'] == ph]
        if o:
            a.plot(fr / 1000, np.mean(o, 0), 'k', lw=1.6, label='ours (n=%d)' % len(o))
        a.set_title(ph, fontsize=10); a.set_ylim(-70, 10); a.grid(alpha=.3)
        if a.get_legend_handles_labels()[0]: a.legend(fontsize=6, loc='lower left')
    for a in ax[-1]: a.set_xlabel('kHz')
    for a in ax[:, 0]: a.set_ylabel('dB re vowel')
    fig.suptitle('Mean consonant spectrum, dB re the neighbouring vowel: ours (black) vs NUS-48E men (blue) / women (red)')
    fig.tight_layout(); p = os.path.join(FIG, 'harness_%s_phones.png' % tag); fig.savefig(p, dpi=80); plt.close(fig)
    return p


def lcs_map(ref, hyp):
    d = np.zeros((len(ref) + 1, len(hyp) + 1), int)
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i, j] = d[i - 1, j - 1] + 1 if ref[i - 1] == hyp[j - 1] else max(d[i - 1, j], d[i, j - 1])
    i, j, m = len(ref), len(hyp), {}
    while i > 0 and j > 0:
        if ref[i - 1] == hyp[j - 1]: m[i - 1] = j - 1; i -= 1; j -= 1
        elif d[i - 1, j] >= d[i, j - 1]: i -= 1
        else: j -= 1
    return m


def singer_words(path, seconds=8.5):
    """Whisper word times for a VocalSet row line: {ref_index: (start, end)} and the audio."""
    import judge_words as JW
    from scipy.signal import resample_poly
    sr, x = M4.read_wav(path)
    x = x[:int(seconds * sr)]
    g = np.gcd(sr, 16000)
    y = resample_poly(x, 16000 // g, sr // g).astype(np.float32); y = y / (np.abs(y).max() + 1e-9) * 0.9
    segs, _ = JW.model().transcribe(y, language='en', beam_size=5, temperature=0.0, condition_on_previous_text=False,
                                    vad_filter=False, word_timestamps=True)
    hw = [(re.sub(r"[^a-z']", '', w.word.lower()), w.start, w.end) for s in segs for w in s.words]
    m = lcs_map(REF_WORDS, [h[0] for h in hw])
    return {i: (hw[j][1], hw[j][2]) for i, j in m.items()}, x, sr


def pick_singers(n=2):
    got = []
    for f in sorted(glob.glob(os.path.join(HERE, 'refs', 'vocalset', 'male*', 'excerpts', 'straight', 'm*_row_straight.wav'))):
        if os.path.basename(f).startswith('m9_'):
            continue                                   # m9 sings an octave up (as judge_words / m3)
        w, x, sr = singer_words(f)
        if len(w) >= 8:
            got.append((os.path.basename(f)[:-4], w, x, sr))
        if len(got) == n:
            break
    return got


def draw(ax, x, sr, t0, t1, marks=None, labels=None):
    f, t, D = spec(x[int(max(0, t0) * sr):int(t1 * sr)], sr)
    ax.imshow(D, origin='lower', aspect='auto', cmap='magma', extent=[max(0, t0), max(0, t0) + t[-1], 0, f[-1] / 1000], vmin=-70, vmax=0)
    for m in (marks or []):
        ax.axvline(m, color='c', lw=.6, ls='--')
    for m, l in zip(marks or [], labels or []):
        ax.text(m, 9.6, l, color='c', fontsize=7, va='top')


def fig_line(x, sr, ts, singers, tag):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1 + len(singers), 1, figsize=(16, 3.2 * (1 + len(singers))))
    ow = [max(0.0, ts[n[0]] - PRE) for n in NOTE_OF_WORD]
    draw(ax[0], x, sr, 0, ts[-1], ow, REF_WORDS); ax[0].set_title('ours (words at the score\'s note starts)')
    for a, (name, w, xs, srs) in zip(ax[1:], singers):
        draw(a, xs, srs, 0, max(e for s, e in w.values()) + 0.3, [w[i][0] for i in sorted(w)], [REF_WORDS[i] for i in sorted(w)])
        a.set_title('%s (Whisper word starts)' % name)
    for a in ax: a.set_ylabel('kHz'); a.set_xlabel('s')
    fig.tight_layout(); p = os.path.join(FIG, 'harness_%s_line.png' % tag); fig.savefig(p, dpi=70); plt.close(fig)
    return p


def fig_words(x, sr, ts, singers, tag):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    nw = len(REF_WORDS); nc = 1 + len(singers)
    fig, ax = plt.subplots(nw, nc, figsize=(3.6 * nc, 1.7 * nw))
    for i in range(nw):
        n = NOTE_OF_WORD[i]
        draw(ax[i, 0], x, sr, max(0, ts[n[0]] - PRE - 0.05), ts[n[-1] + 1] + 0.05)
        ax[i, 0].set_ylabel(REF_WORDS[i], fontsize=9)
        for c, (name, w, xs, srs) in enumerate(singers, 1):
            if i in w:
                draw(ax[i, c], xs, srs, w[i][0] - 0.05, w[i][1] + 0.05)
            else:
                ax[i, c].axis('off')
    ax[0, 0].set_title('ours', fontsize=9)
    for c, (name, w, xs, srs) in enumerate(singers, 1):
        ax[0, c].set_title(name, fontsize=9)
    fig.tight_layout(); p = os.path.join(FIG, 'harness_%s_words.png' % tag); fig.savefig(p, dpi=70); plt.close(fig)
    return p


def main():
    tag = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'geo'
    os.makedirs(FIG, exist_ok=True)
    if '--no-render' in sys.argv:
        meta = json.load(open(os.path.join(REN, 'harness_%s.json' % tag)))
        wav = os.path.join(REN, meta['wav'])
    else:
        wav, meta = render_ours(tag)
    recs, x, sr, ts = measure_ours(wav, meta)
    refp = os.path.join(REN, 'm4_consonant_reference.json')
    ref = json.load(open(refp)) if os.path.exists(refp) else None
    cmp = compare(recs, ref)
    print_compare(cmp)
    json.dump(cmp, open(os.path.join(REN, 'harness_%s_compare.json' % tag), 'w'), indent=1)
    if os.path.exists(os.path.join(REN, 'm4_consonant_spectra.npz')):
        print('figure:', fig_phones(recs, tag))
    singers = pick_singers(2)
    print('real singers used:', [s[0] for s in singers])
    print('figure:', fig_line(x, sr, ts, singers, tag))
    print('figure:', fig_words(x, sr, ts, singers, tag))


if __name__ == '__main__':
    main()

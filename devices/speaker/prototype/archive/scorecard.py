"""The fixed scorecard (PLAN §5, 2026-11-05): the same three lines, the same measures, every iteration.

Lines: the row line (VocalSet tempo, `judge.ROW_NOTES`) and two lines typed fresh: iteration 0 sang them at 0.45 s per
syllable (SC_FRESH=i0 reproduces it); from iteration 1 they use `lyrics.default_notes` (C1: singers' syllable timing).
Measures (all existing tools, same code as on real singers):
  words     Whisper small.en, share of the line's words heard in order (`judge_words.recall`); singers' row line = 1.00
  edges     consonant boundaries above the NUS men's p90 for steepness or 1-ms spikes (`m16_edges`)
  phones    per consonant, the M4 measures inside the men's sung IQR (`spectro_compare.compare`), count inside / total
  pitch     per-note cents (`s3g_soft.report`), worst |cents|
  time      render seconds per second of audio (reported only; no budget)
Usage (prototype/): python3 scorecard.py TAG [line ...]   -> ../renders/scorecard_TAG.json, ../renders/sc_TAG_<line>.mp3
"""
import os, sys, json, time, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import judge

import lyrics as _LY
# iteration 0 sang the fresh lines at 0.45 s per syllable; from iteration 1 (C1, R4) they take lyrics.default_notes
FRESH_DEFAULT = os.environ.get('SC_FRESH', 'c1')
LINES = {
    'row': (judge.ROW_TEXT, judge.ROW_NOTES),
    'sells': ('She sells sweet wine to you', [(50, 0.45)] * 6 if FRESH_DEFAULT == 'i0' else _LY.default_notes('She sells sweet wine to you')),
    'moon': ('Give me the moon and the cold night', [(50, 0.45)] * 8 if FRESH_DEFAULT == 'i0' else _LY.default_notes('Give me the moon and the cold night')),
}


def phone_recs(wav, meta):
    """R2 (2026-11-05): our consonant token = the score's consonant interval [t_on, t_off] (the hold: what a labeller marks);
    /r/ (no hold) keeps spectro_compare's half-transition window. Vowels as in spectro_compare.ours_seq."""
    import spectro_compare as SPC, m4_consonant_reference as M4, score as SC
    cons = []
    for k, ph, a, b, p in meta['events']:
        if b - a > 1e-6:
            cons.append((a, b, p.lower()))
        else:
            tin, tout = SC.trans(p); cons.append((a - 0.5 * tin, b + 0.5 * tout, p.lower()))
    # R7b (2026-11-05): vowels = the gaps between consonant tokens (>= 40 ms), up to the line end. spectro_compare's
    # note-based vowel windows run backwards on 0.35 s notes (C1) and took the lead-in silence as the first vowel.
    cons.sort(); end = float(np.sum([d for m, d in meta['notes']]))
    edges_ = [(0.0, 0.0)] + [(a, b) for a, b, q in cons] + [(end, end)]
    vow = []; reach = 0.0
    for (a0, b0), (a1, b1) in zip(edges_[:-1], edges_[1:]):
        reach = max(reach, b0)
        if a1 - reach >= 0.04 and reach > 0.0: vow.append((reach, a1, 'aa'))
    sr, x = M4.read_wav(wav)
    recs, _ = M4.measure_array(x, sr, sorted(cons + vow), 'ours', 'sung', check_align=False)
    return recs


def run_line(tag, name):
    import singer as S, lyrics as LY, score as SC, s3g_soft as Q, judge_words as JW, m16_edges as E, m4_consonant_reference as M4
    import spectro_compare as SPC
    text, notes = LINES[name]
    t0 = time.time()
    art = SC.build(LY.parse(text, notes), S.CPS)
    y, log = S.sing(None, P0=5.7, art=art)
    secs = time.time() - t0
    r = Q.report(y, [(m, d, v) for (m, d), v in zip(art['notes'], art['note_vowels'])], 'sc_%s_%s' % (tag, name))
    fn = 'sc_%s_%s' % (tag, name); S.save(y, fn + '.wav')
    wav = os.path.join(REN, fn + '.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '160k', os.path.join(REN, fn + '.mp3')], check=True)
    hyp = JW.transcribe(wav)
    meta = dict(notes=[list(n) for n in art['notes']], events=[[k, ph, float(a), float(b), p] for k, ph, a, b, p in art['events']])
    st = json.load(open(os.path.join(REN, 'm16_edges_real.json')))['stats']
    sr, x = M4.read_wav(wav)
    toks = [(ph if ph in E.PH else p.lower(), a, b) for k, ph, a, b, p in meta['events'] if b > a]
    edges = E.compare(E.measure(x, sr, toks), st, '%s %s' % (tag, name))
    recs = phone_recs(wav, meta)
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    cmp = SPC.compare(recs, ref)
    ins = [c['inside'] for rr in cmp.values() for k, c in rr.items() if k in SPC.CMEAS and c['ref'] is not None]
    cents = [float(c) for c in r['cents']]
    return dict(text=text, heard=hyp, words=round(JW.recall(text.replace('-', ''), hyp), 3), edges_over=edges['n_over'], edges_n=edges['n'],
                edges=edges['rows'], phones_inside=int(sum(ins)), phones_n=len(ins), phones=cmp,
                worst_cents=round(max(abs(c) for c in cents), 1) if cents else None, cents=cents,
                render_s_per_s=round(secs / (len(y) / 44100.0), 1), mp3=fn + '.mp3')


def rephone(tag):
    """recompute the phone measures from the saved renders (no new render)"""
    import singer as S, lyrics as LY, score as SC, spectro_compare as SPC
    p = os.path.join(REN, 'scorecard_%s.json' % tag); out = json.load(open(p))
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    for nm, o in out.items():
        text, notes = LINES[nm]; art = SC.build(LY.parse(text, notes), S.CPS)
        meta = dict(notes=[list(n) for n in art['notes']], events=[[k, ph, float(a), float(b), q] for k, ph, a, b, q in art['events']])
        cmp = SPC.compare(phone_recs(os.path.join(REN, o['mp3'][:-4] + '.wav'), meta), ref)
        ins = [c['inside'] for rr in cmp.values() for k, c in rr.items() if k in SPC.CMEAS and c['ref'] is not None]
        o['phones'] = cmp; o['phones_inside'] = int(sum(ins)); o['phones_n'] = len(ins); o['phone_window'] = 'hold (R2)'
        print(nm, 'phone measures inside IQR %d/%d' % (o['phones_inside'], o['phones_n']))
    json.dump(out, open(p, 'w'), indent=1, default=float)


if __name__ == '__main__':
    if '--rephone' in sys.argv:
        rephone(sys.argv[1]); sys.exit()
    tag = sys.argv[1]; names = sys.argv[2:] or list(LINES)
    p = os.path.join(REN, 'scorecard_%s.json' % tag)
    out = json.load(open(p)) if os.path.exists(p) else {}
    for nm in names:
        out[nm] = run_line(tag, nm)
        o = out[nm]
        print('%-6s words %.2f (%s) | edges over p90 %d/%d | phone measures inside IQR %d/%d | worst cents %s | %.0f s/s'
              % (nm, o['words'], o['heard'], o['edges_over'], o['edges_n'], o['phones_inside'], o['phones_n'],
                 o['worst_cents'], o['render_s_per_s']), flush=True)
        json.dump(out, open(p, 'w'), indent=1, default=float)

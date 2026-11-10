"""Slice 1 judge (plan-slice1-2026-11-03): render the row line with a given articulation builder and measure it with
the same code as the VocalSet singers (m3_row_measure: r, oU glide, y / b vs the note change), then score the
slice criteria C4 / C5 / C7 against the men's measured ranges.
Usage (from prototype/): python3 judge.py [old|geo] -> ../renders/judge_<tag>.json / .mp3"""
import os, sys, json, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_row_measure as M

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(HERE, '..', 'renders')
ROW_TEXT = 'Row row row your boat gent-ly down the stream'
# durations from VocalSet m1's vowel onsets (eyeballed; as sb_listen_b.py 'row')
ROW_NOTES = [(48, 1.08), (48, 0.90), (48, 0.55), (50, 0.35), (52, 0.90), (52, 0.50), (50, 0.45), (52, 0.60), (53, 0.35), (55, 1.20)]


def render(tag, builder):
    import singer as S, lyrics as LY, s3g_soft as Q
    art = builder(LY.parse(ROW_TEXT, ROW_NOTES), S.CPS)
    y, log = S.sing(None, P0=float(os.environ.get('JUDGE_P0', '5.7')), art=art)
    r = Q.report(y, [(m, d, v) for (m, d), v in zip(art['notes'], art['note_vowels'])], 'judge_' + tag)
    fn = 'judge_' + tag
    S.save(y, fn + '.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(REN, fn + '.wav'), '-b:a', '160k',
                    os.path.join(REN, fn + '.mp3')], check=True)
    return os.path.join(REN, fn + '.wav'), [float(c) for c in r['cents']], art


def measure(wav):
    old = M.path
    M.path = lambda s, style: wav
    try:
        a = M.measure('m0')
        b = M.measure2('m0')
    finally:
        M.path = old
    return a, b


def criteria(a, b):
    ref = json.load(open(os.path.join(REN, 'm3_row_measure.json')))['male']
    mid = [x for x in a['r'] if not x['first']]
    def rng(v, lo, hi): return v is not None and lo <= v <= hi
    def med(k): v = [x[k] for x in mid if x[k] is not None]; return float(np.median(v)) if v else None
    c = {}
    c['C4'] = dict(dur50=med('dur50'), dur90=med('dur90'), entry=med('entry'), exit=med('exit'),
                   level_dip=med('level_dip_db'))
    c['C4']['pass_'] = bool(rng(c['C4']['dur50'], 0.08, 0.15) and rng(c['C4']['dur90'], 0.22, 0.38) and
                            rng(c['C4']['entry'], 0.11, 0.20) and rng(c['C4']['exit'], 0.10, 0.13) and
                            (c['C4']['level_dip'] is not None and c['C4']['level_dip'] <= 8))
    bc = b.get('b_closure_mid_minus_note')
    c['C5'] = dict(b_closure_mid_minus_note=bc, pass_=bool(bc is not None and -0.045 <= bc <= -0.010))
    ch = [x['f2_change_pct_20_80'] for x in a['ow']]
    p25 = ref['summary']['ow_f2_change']['p25']          # singers' F2 change (negative = falls); ours must fall at least as much
    c['C7'] = dict(ours=ch, singers_p25=p25, pass_=bool(ch and np.median(ch) <= p25))
    # C7 as meant (criterion error found 2026-11-03, plan-slice1 "Corrections"): the glide inside the singers'
    # inter-quartile range of F1 and F2 change (their F2 change spans -6.3 ... +22.8 %; F1 falls -12.1 ... -2.8 %)
    s = ref['summary']; c1 = [x['f1_change_pct_20_80'] for x in a['ow']]
    in_ = lambda v, k: s[k]['p25'] <= v <= s[k]['p75']
    c['C7b'] = dict(f1=c1, f2=ch, f1_iqr=(s['ow_f1_change']['p25'], s['ow_f1_change']['p75']),
                    f2_iqr=(s['ow_f2_change']['p25'], s['ow_f2_change']['p75']),
                    pass_=bool(ch and c1 and in_(np.median(c1), 'ow_f1_change') and in_(np.median(ch), 'ow_f2_change')))
    c['C2_row'] = dict(y_f2_peak=b.get('y_f2_peak'), singers=ref['timing_summary'].get('y_f2_peak'))
    c['r_f3_min'] = dict(ours=med('f3_min'), singers=ref['summary']['r_f3_min'])
    return c


if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'old'
    builder_tag = tag.split('_')[0]
    if builder_tag == 'old':
        import articulate as AR; builder = AR.build
    else:
        import score as SC; builder = SC.build
    wav, cents, art = render(tag, builder)
    a, b = measure(wav)
    fig = os.path.join(M.FIG, 'm3_row_m0.png')
    if os.path.exists(fig): os.replace(fig, os.path.join(M.FIG, 'judge_%s_tracks.png' % tag))
    c = criteria(a, b)
    out = dict(tag=tag, cents=cents, r=a['r'], ow=a['ow'], timing=b, criteria=c)
    json.dump(out, open(os.path.join(REN, 'judge_%s.json' % tag), 'w'), indent=1)
    os.remove(wav)
    for k, v in c.items(): print(k, v)
    print('cents per note', np.round(cents, 1).tolist())

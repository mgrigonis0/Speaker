"""Run perf_analysis + harm_analysis over the reference library and summarise per style group.

References (not stored in the repo; fetch with tools/fetch_references.sh):
  refs/vocalset/<singer>/...   VocalSet 1.1 subset (Wilkins et al. 2018, CC BY 4.0, Zenodo 1203819):
                               excerpts (straight, vibrato), long tones (straight, messa, forte, pp; vowel a),
                               scales (breathy, belt, vocal_fry, straight, vibrato; vowel a); 20 singers
  refs/vocobox/...             vocobox human-voice-dataset (MIT): one male, held notes D2-A4

Groups = (context, technique, sex). Output: ../renders/ref_analysis.json  {"files": {...}, "groups": {...}}
Run from prototype/:  python3 ref_analysis.py [refs_dir]
"""
import os, sys, json, glob, re
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import perf_analysis as P
import harm_analysis as H

REFS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(P.HERE, 'refs')
PERF_KEYS = ['flux_db', 'swell_level_std_db', 'swell_tilt_std_db', 'swell_slope_tilt_per_level',
             'swell_corr_level_tilt', 'whole_corr_level_tilt', 'vibrato_rate_hz', 'vibrato_extent_cents',
             'vibrato_rate_cycle_cv_pct', 'vibrato_extent_cycle_cv_pct', 'vibrato_level_am_db',
             'drift_below3hz_cents', 'fine_above12hz_cents', 'swell_peak_position']
HARM_KEYS = ['flicker_fast_db', 'flicker_resid_db', 'resid_coherence', 'flicker_vib_db', 'fast_coherence', 'offphase', 'slope_ratio', 'gap_depth_db']
BANDS = ['0-1k', '1-2k', '2-4k', '4-8k']


def items():
    out = []
    for f in sorted(glob.glob(os.path.join(REFS, 'vocalset', '*', '*', '*', '*.wav'))):
        singer, ctx, tech = f.split(os.sep)[-4:-1]
        sex = 'female' if singer.startswith('female') else 'male'
        out.append((f, f'{ctx}/{tech}/{sex}', sex))
    for f in sorted(glob.glob(os.path.join(REFS, 'vocobox', 'data', 'voices', 'martin', 'notes', 'exports', 'mono', '*.wav'))):
        out.append((f, 'vocobox/notes/male', 'male'))
    return out


def one(arg):
    f, group, sex = arg
    try:
        x = P.load_wav(f)
        lo, hi = (65, 600) if sex == 'male' else (130, 1100)
        ft = P.features(x, lo, hi)
        ps = P.stats(ft)
        hs = H.analyse(x, ft)
        return f, group, {k: ps[k] for k in PERF_KEYS}, hs
    except Exception as e:                                           # a broken file must not stop the run
        return f, group, {'error': repr(e)}, {}


def summarise(files):
    groups = {}
    for f, (group, ps, hs) in files.items():
        groups.setdefault(group, []).append((ps, hs))
    out = {}
    for g, rows in sorted(groups.items()):
        s = {'n_files': len(rows)}
        for k in PERF_KEYS:
            v = [r[0].get(k) for r in rows if r[0].get(k) is not None]
            s[k] = [round(float(np.percentile(v, q)), 2) for q in (25, 50, 75)] if v else None
        for b in BANDS:
            for k in HARM_KEYS:
                v = [r[1][b][k] for r in rows if r[1] and r[1].get(b) and r[1][b].get(k) is not None]
                s[f'{k}@{b}'] = [round(float(np.percentile(v, q)), 2) for q in (25, 50, 75)] if v else None
        out[g] = s
    return out


if __name__ == '__main__':
    its = items()
    print(len(its), 'files', flush=True)
    files = {}
    with ProcessPoolExecutor(max(1, os.cpu_count() - 1)) as ex:
        for i, (f, group, ps, hs) in enumerate(ex.map(one, its, chunksize=2)):
            files[os.path.relpath(f, REFS)] = (group, ps, hs)
            if i % 25 == 0:
                print(i, flush=True)
    res = {'files': {k: dict(group=g, perf=p, harm=h) for k, (g, p, h) in files.items()}, 'groups': summarise(files)}
    json.dump(res, open(os.path.join(P.HERE, '..', 'renders', 'ref_analysis.json'), 'w'), indent=1)
    for g, s in res['groups'].items():
        print(f"{g:34s} n={s['n_files']:3d} resid {[s[f'flicker_resid_db@{b}'] and s[f'flicker_resid_db@{b}'][1] for b in BANDS]} "
              f"rcoh {[s[f'resid_coherence@{b}'] and s[f'resid_coherence@{b}'][1] for b in BANDS]} "
              f"slope {s['swell_slope_tilt_per_level'] and s['swell_slope_tilt_per_level'][1]}")

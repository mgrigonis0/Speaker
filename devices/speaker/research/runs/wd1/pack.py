"""wd2: a search's best point as settings a normal render takes. python3 pack.py SEX BASEFILE BEST.json NAME [K]  -> wd2/NAME.posture.json and prints the settings
(K = how far from the base toward the winner, 0..1; numbers of the settings are blended from today's body.json / the base file)"""
import sys, os, json
sex, basef, best, name = sys.argv[1:5]; K = float(sys.argv[5]) if len(sys.argv) > 5 else 1.; H = os.path.dirname(os.path.abspath(__file__)); b = json.load(open(best)); D = {k: v['value'] for k, v in json.load(open(H + '/../../../prototype/body.json')).items() if isinstance(v, dict) and 'value' in v}
DEF = {'SPEAKER_ALVPLACE': '0', 'SPEAKER_AFFR_CK': '1', 'SPEAKER_WOPEN': '1', 'SPEAKER_CODA_K': '1', 'SPEAKER_CVT': '0.035', 'V2_PIRI_X': '2.0', 'V2_EPI_L': '2.4', 'V2_EPI_A': '0.30', 'SPEAKER_DRIFT': '0'}
base = dict(p.split('=', 1) for p in open(basef).read().split() if '=' in p) if basef != '-' else {}; j = os.path.abspath(H + '/../wd2/%s.posture.json' % name); json.dump({k: dict(x=v) for k, v in b.get('x', {}).items()}, open(j, 'w'), indent=1); out = dict(base)
if os.environ.get('PACK_ADD'):                                          # for a ladder from today's settings: the search's own base file counts as change too
    b['env'] = {**dict(p.split('=', 1) for p in open(os.environ['PACK_ADD']).read().split() if '=' in p), **b.get('env', {})}
for k, v in b.get('env', {}).items():
    a = float(base.get(k, D.get(k, DEF.get(k, v)))); out[k] = '%.5g' % (a * (float(v) / a) ** K if k == 'V2_OPOLE' else a + K * (float(v) - a))
if b.get('x'): out['SPEAKER_POSTX_' + ('F' if sex == 'female' else 'M')] = '../research/runs/wd2/%s.posture.json' % name; out['SPEAKER_POSTX_K'] = '%g' % K
print(' '.join('%s=%s' % q for q in out.items()))

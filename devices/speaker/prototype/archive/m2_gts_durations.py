"""Phase M2: second sung corpus for the M1 durations: GTSinger English (EN-Tenor-1 male; EN-Alto-1/2 female, held out).
Natural singing = Control_Group; speech = Paired_Speech_Group (same lyric). Manual phone alignment (ARPAbet).
TextGrids fetched from huggingface GTSinger/GTSinger into $GTS_DIR (names: <singer>__<tech>__<song>__<group>__<n>.TextGrid).
Licence CC BY-NC-SA 4.0: used for statistics only, nothing redistributed. Output renders/m2_gts_durations.json."""
import os, glob, json, re
import m1_nus_durations as m1

GTS = os.environ.get('GTS_DIR', '/home/claude/data/gts')
HERE = os.path.dirname(os.path.abspath(__file__))


def phones(path):
    s = open(path, encoding='utf-8', errors='ignore').read()
    blk = s.split('name = "phone"')[1].split('class = "IntervalTier"')[0]
    out = []
    for a, b, t in re.findall(r'xmin = ([\d.]+)\s*xmax = ([\d.]+)\s*text = "([^"]*)"', blk):
        ph = t.lower().strip('012')
        ph = 'sil' if ph.startswith('<') or ph == '' else ph
        out.append((ph, float(b) - float(a)))
    return out


def group(singer):
    sung, rd, pairs = [], [], []
    for f in sorted(glob.glob(os.path.join(GTS, singer + '__*__Control_Group__*.TextGrid'))):
        ts = m1.tokens(phones(f)); sung += ts
        fr = f.replace('__Control_Group__', '__Paired_Speech_Group__')
        if os.path.exists(fr):
            tr = m1.tokens(phones(fr)); rd += tr; pairs += m1.pair(ts, tr)
    return sung, rd, pairs


def main():
    res = {'source': 'GTSinger English (Zhang et al. 2024), manual phone alignment', 'fit': 'male (EN-Tenor-1)',
           'held_out': 'female (EN-Alto-1, EN-Alto-2)'}
    gm = group('EN-Tenor-1')
    gf = [group(s) for s in ('EN-Alto-1', 'EN-Alto-2')]
    gf = tuple(sum((g[i] for g in gf), []) for i in range(3))
    res['male'] = m1.stats(*gm); res['female'] = m1.stats(*gf)
    nus = json.load(open(os.path.join(HERE, '..', 'renders', 'm1_nus_durations.json')))
    print('%-16s %18s %18s %10s %10s' % ('class|pos', 'GTS male med n', 'GTS female med', 'NUS male', 'NUS fem'))
    cmp = {}
    for k in ['stop_vl|CV', 'stop_vd|CV', 'fric_vl|CV', 'fric_vd|CV', 'nasal|CV', 'nasal|VC', 'liquid|CV', 'liquid|VC',
              'glide|CV', 'phone:r|CV', 'phone:l|CV', 'phone:w|CV', 'phone:y|CV', 'phone:s|CV', 'phone:t|CV', 'vowel']:
        g = res['male'].get(k, {}).get('sung'); gfm = res['female'].get(k, {}).get('sung')
        nm = nus['male'].get(k, {}).get('sung'); nf = nus['female'].get(k, {}).get('sung')
        cmp[k] = dict(gts_m=g and g['med'], gts_f=gfm and gfm['med'], nus_m=nm and nm['med'], nus_f=nf and nf['med'])
        print('%-16s %8s %5s %12s %10s %10s' % (k, g and '%.3f' % g['med'], g and g['n'], gfm and '%.3f' % gfm['med'],
                                               nm and '%.3f' % nm['med'], nf and '%.3f' % nf['med']))
    res['vs_nus'] = cmp
    print('stretch male:', json.dumps(res['male']['stretch_with_vowel']))
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'm2_gts_durations.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

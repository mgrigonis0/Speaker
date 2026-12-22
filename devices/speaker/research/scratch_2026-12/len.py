import pickle, numpy as np, sys
R_ = [e for e in pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) if e['take'].startswith('vs_') and e['take'].endswith('_straight')]
SEX = lambda e: 'man' if ('male' in e['singer'] and 'female' not in e['singer']) else 'woman'
for tag in sys.argv[1:]:
    O_ = pickle.load(open('/home/claude/data/d108%s/events.pkl' % tag, 'rb'))
    row = []
    for c in ('L', 'R', 'M', 'N', 'W', 'D', 'T', 'B'):
        for sx in ('man', 'woman'):
            r = [e['dur'] for e in R_ if 'cons' in e and e['cons'] == [c] and SEX(e) == sx]; o = [e['dur'] for e in O_ if 'cons' in e and e['cons'] == [c] and SEX(e) == sx]
            if r and o: row.append('%s%s %.0f/%.0f' % (c, sx[0], np.median(o) * 1000, np.median(r) * 1000))
    print(tag or 'today', ' '.join(row))

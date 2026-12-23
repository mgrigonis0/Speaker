"""Take the 'row' excerpts out of the VocalSet parquet mirror: DATA/vsrow/*.wav and DATA/vocalset/data_by_singer/<singer>/excerpts/straight/*.wav.
'row_straight.wav' (no singer in its name) is male8 by elimination: the only singer without a straight take. python3 -I setup_rows.py DATA"""
import sys, glob, os, re
import pyarrow.parquet as pq
D = sys.argv[1]; os.makedirs(D + '/vsrow', exist_ok=True); os.makedirs(D + '/vsmore', exist_ok=True)
for p in sorted(glob.glob(D + '/vsq/*.parquet')):
    for b in pq.ParquetFile(p).iter_batches(batch_size=16, columns=['audio']):
        for a in b.column(0).to_pylist():
            f = os.path.basename(a['path'])
            if 'row' in f and 'arrow' not in f and f.endswith('.wav'):
                f = 'm8_row_straight.wav' if f == 'row_straight.wav' else f; open(D + '/vsrow/' + f, 'wb').write(a['bytes'])
            if re.fullmatch(r'[fm]\d+_(caro_straight|dona_straight|row_vibrato)\.wav', f): open(D + '/vsmore/' + f, 'wb').write(a['bytes'])
for f in glob.glob(D + '/vsrow/*row_straight.wav'):
    m = re.match(r'([fm])(\d+)_', os.path.basename(f))
    if m: d = '%s/vocalset/data_by_singer/%s%s/excerpts/straight/' % (D, dict(f='female', m='male')[m[1]], m[2]); os.makedirs(d, exist_ok=True); open(d + os.path.basename(f), 'wb').write(open(f, 'rb').read())
print(len(glob.glob(D + '/vsrow/*.wav')), 'row files')

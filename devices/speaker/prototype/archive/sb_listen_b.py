"""Stage B listening pack: the test lyric and a phrase with s, sh, w, y and voiceless consonants, from text.
Usage (from prototype/): python3 sb_listen_b.py [lyric|second]  -> ../renders/sb_b_<name>.mp3 / .json"""
import sys, os, json, subprocess; sys.path.insert(0, '.')
import singer as S, articulate as AR, lyrics as LY, s3g_soft as Q
from s2z_render import events
PHRASES = {'lyric': (LY.TEST_TEXT, LY.TEST_NOTES),
           'second': ('She sells sweet wine to you', [(49, .5), (52, .45), (56, .6), (54, .45), (52, .45), (49, 1.2)]),
           # VocalSet "row" excerpt, first line; durations from male1's vowel onsets (eyeballed from the spectrogram,
           # research/fig/row_ref_spectro.png; to be replaced by measured segmentation)
           'row': ('Row row row your boat gent-ly down the stream',
                   [(48, 1.08), (48, 0.90), (48, 0.55), (50, 0.35), (52, 0.90), (52, 0.50), (50, 0.45), (52, 0.60), (53, 0.35), (55, 1.20)])}
name = sys.argv[1] if len(sys.argv) > 1 else 'lyric'
text, notes = PHRASES[name]
art = AR.build(LY.parse(text, notes), S.CPS)
y, log = S.sing(None, P0=5.7, art=art)
r = Q.report(y, [(m, d, v) for (m, d), v in zip(art['notes'], art['note_vowels'])], name)
d = os.path.join(S.HERE, '..', 'renders'); fn = f'sb_b_{name}'
S.save(y, fn + '.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, fn + '.wav'), '-b:a', '160k', os.path.join(d, fn + '.mp3')], check=True)
os.remove(os.path.join(d, fn + '.wav'))
json.dump(dict(text=text, cents=[float(c) for c in r['cents']], snap=float(r['snap']), events=len(events(y))), open(os.path.join(d, fn + '.json'), 'w'), indent=1)

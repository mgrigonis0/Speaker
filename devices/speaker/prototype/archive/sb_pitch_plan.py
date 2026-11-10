"""Stage B: is the lyric's pitch error in the plan (static) or in the phrase (dynamic)?
For each note: steady simulations (singer.f0_at) on the note's vowel at its own length, at the controls the phrase
uses at 30 / 50 / 70 % of the note: feed-forward CT (incl. the articulated-vowel term) + the pitch-pressure
compensation, at the planned breath pressure there (swell shape). Compared with the phrase rendered with the reflex
off (feed-forward only). Usage (from prototype/): python3 sb_pitch_plan.py -> ../renders/sb_pitch_plan.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import singer as S, articulate as AR, phys_glottis as G


def run():
    art = AR.build(AR.LYRIC, S.CPS)
    _, pl = S.sing(None, P0=5.7, art=art, plan_only=True)
    R = []
    for k, (m, d) in enumerate(pl['notes']):
        S.set_tract(art['note_areas'][k], art['note_lens'][k], 'diag_' + art['note_vowels'][k])
        b0 = pl['bounds'][k]; b1 = pl['bounds'][k + 1] if k + 1 < len(pl['bounds']) else pl['nchunk']
        row = dict(note=k, vowel=art['note_vowels'][k], plan=None, mid=[])
        f = S.f0_at(pl['note_act'][k], pl['Pn'][k]); row['plan'] = round(1200 * np.log2(f / S.midi_hz(m)), 1)
        for u in (0.3, 0.5, 0.7):
            i = int(b0 + u * (b1 - b0)); s0 = i * S.CH
            P_mid = float(np.mean(pl['Pl'][s0:s0 + S.CH])) / G.CMH2O
            dP = P_mid - float(pl['pnom'][s0])
            comp = -pl['dfdp'][k] * pl['dadf'][k] * dP
            f = S.f0_at(max(0.0, float(pl['ff'][i]) + comp), P_mid)
            row['mid'].append(round(1200 * np.log2(f / S.midi_hz(m)), 1))
        R.append(row); print(row, flush=True)
    json.dump(R, open('../renders/sb_pitch_plan.json', 'w'), indent=1)
    return R


if __name__ == '__main__':
    run()

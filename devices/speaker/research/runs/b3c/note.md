# b3c — step 3b closes (Opus, 2026-11-12 16:20-19:30): plan revision 8, row 2

Decision record: `../../plan-2026-11-11.md`, revision 8 (Fable: k = 1.15 held, not fitted). Rows: `runs/b3c_m` (the men's
64) and `runs/b3c_w` (the women's 64), both rendered from `body.json` alone, no `--set`.

**Question.** Does `body.json` now hold 3b exactly: do the men's and the women's 64, rendered with no override, reproduce
the rows 3b was decided on (`s8_mk115`, `s8_wk115`)?

**Prediction (revision 8, row 2).** To the decimal: men 10.38 dB, gap +2.35, failing 2.7 %, p90 16.3, stop edges test
31.5 ± 0.5; women failing 8.2 %, her gap +1.41, 0 non-finite. If a closing row differs, a setting in `body.json` is not
the row's: stop point S2.

**What changed.** `body.json` declares `SPEAKER_PITCHMAP` 1, `SPEAKER_BREATH_P` 5.7 (the reference by the body's own folds
is the code's default rule), `SPEAKER_EAR_N` 2 and `SPEAKER_OPEN_K` 1.15 (held, not fitted), each with kind, since and
why. `score.py`'s comments on `EAR_N` and `OPEN_K` say so. Nothing else in the body.

**Reading.**
1. **The prediction holds, both rows, to the decimal.** Men (`b3c_m` against `s8_mk115`): all 10.38 / gap +2.35, fit
   10.44 / +2.66, test 10.30 / +2.12; every class and every phone identical; failing 2.7 % (fit 4.4, test 1.1), p90 16.3,
   0 silent; stop edges fit / test / all 40.2 / **31.5** / 34.2 dB; 0 non-finite. Women (`b3c_w` against `s8_wk115`): all
   10.99 / gap **+1.41**, every class and phone identical; failing **8.2 %** (silent 5, > 50 cents 7.1 %), p90 40.5;
   **0 non-finite**. The scoreboards' settings now read `source: body.json` for all four.
2. **The gate did not move.** `gate.py record` wrote back the same reference byte for byte: the gate's three lines go
   through `v2.plan`, not through `score.pitch_command` / `breath` / `ear` / the opening, so 3b's settings are not on
   its path. Recorded once, as the row asks; nothing to commit in `gate_ref.json`. (A gate check that does go through
   3b's path would be a held line rendered as the bench renders it: not added, noted.)
3. **Baseline** → `b3c_m` (the men's closing row).
4. **Her own note bands** (row 1): `m1.py balance / bynote --women` now uses < 270, 270-330, 330-400, 400-470, ≥ 470 Hz.
   On `s8_wk115` the table is Fable's to the decimal (slope 5-8 kHz +6.1 dB / octave re 100-500 Hz, +13.65 re
   0.5-2 kHz); the stored `balance_women.json` of `s8_wk115` / `s8_wk120` were rewritten from their stored tokens.
5. **The listening page** (`../../listening/s3b.json`, key `s3b.key.json`; sent to the user as a zip, the NUS audio
   stays off git): 16 blind pairs, four sets of four, every A side the closing row:
   - the breath: constant 5.7 (`b3c_m_p57`, `SPEAKER_BREATH_P=0`) against the breath, men's phrases with notes above
     230 Hz (JLEE 15 p03, JTAN 15 p07, JLEE 05 p05, VKOW 05 p04). Revision 6's rule: constant preferred in ≥ 3 of 4 → S2.
   - `V2_BL` 2.25 (`b3c_m_bl`; VKOW 20 p06, JTAN 15 p06, JLEE 11 p05, VKOW 05 p02).
   - `V2_SING` 0 (`b3c_m_ns`; VKOW 20 p07, JTAN 20 p02, JLEE 05 p07, VKOW 11 p04): the ear sets the default.
   - the women's reference 312 (`b3c_w312`, `SPEAKER_BREATH_REF=length`) against 203, her phrases where the two
     pressures differ most (+3.6 to +3.9 cmH2O on average: PMAR 15 p03, NJAT 15 p04, MPOL 11 p01, PMAR 05 p04).
     Revision 7's rule: 312 preferred in ≥ 3 of 4 → S2 before step 4.
   All 16 variant renders finite. **Not answered yet**; 3b is closed in `body.json` and the records, and the page decides
   the four open values. The page and `tools/listening_page.*` now say "the singer" (women's pairs; the singer's clip is
   cut from any render's JSON when the phrase has no r41 render).
6. **Discovery lines** in the map: node 03 (the breath's floor, its tilt with the note, the reference by the folds and her
   pressures), 04 (the second-harmonic crossing, her folds' pitch and threshold, the command's bound, the lock's depth in
   lines, 3b's settings), 05 (the branch edge), 10 (the men's nasals −0.08 dB paired), 11 (the noise source's feedback),
   12 (paired tokens; her note bands).

**Listening session 3, answered (user, 2026-11-12 21:42; `../../listening/s3b.answers.json`, scored against `s3b.key.json`).**
- the breath: **the breath preferred 4 of 4** over constant 5.7 → the breath stays; no S2.
- the women's reference: **203 preferred 4 of 4** over 312 → the reference by her own folds stays; no S2.
- `V2_BL` 2.25: 2 of 4 each way → no preference; the code's default stays.
- `V2_SING` 0: on preferred 2, off 1, no difference 1 → stays on.
No notes written. 3b is closed by the ear as well.

**For step 8 (the woman's voice, written down here, not acted on).**
- Her h is **+14.0 dB (0.3-3 kHz) / +19.9 dB (1-10 kHz) over the singer** on 3b's settings, against the men's +7.7 /
  +16.4, at every note band (`runs/b3c_w/asp_bynote.json`, `runs/st4`); her breath after p t k rises **+9.9 / +13.3 dB per
  octave of her note** (men −4.7 / +0.5) and stands +7.9 dB over the singer at 3-8 kHz on 330-400 Hz notes. Both are
  `V2_ASP` 9 at her 9-15 cmH2O: the pressure comes from folds that need a man's breath for her notes (revision 7's debt).
- Her stop edges on the women's 64 (`stop_edges.py b3c_w women`, new mode): fit / test / all 32.7 / **34.3** / 29.1 dB
  (men 40.2 / 31.5 / 34.2); her b hold is dead on the fit songs (hold −60 against the singer's −35) and her b / g closings
  +25 / +30 dB.
- The 312 / 203 pair set will say whether her breath at a man's threshold is heard as better or worse than at a woman's.

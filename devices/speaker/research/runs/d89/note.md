# d89: her clarity meter and line bench (female run, step 1)

**Question.** How clear are her words, against real women singing the same line? (The user: clarity is the guard; d86 /
d87's "who knew" was a loss the meters did not show.)

**Prediction.** Far below the women; below the man on the same suite lines.

**Mechanism.** `d89_bench.py`: Row Row Row Your Boat as each of VocalSet's women 1-9 sang it (straight; their notes,
times, syllables from Annotated-VocalSet; CC BY 4.0), rendered in her body, joined with their rests; plus the 16 suite lines
n0-n7, m0-m7 an octave up. Whisper word accuracy (clipped at 0). The real women through the same Whisper (`--women`).

**Tunnel check.** 1. Her words. 2. A whole-sound measure against real women. 3. Clarity as people hear it. 4. All her
lines. 5. "who knew".

**Evidence.** Real women: 0.975 (8 of 9 perfect; `women.json`). Hers today (`today.json`): Row 0.265, suite 0.350,
clarity 0.308; the man on the same 16 lines (d76 / d77): 0.48-0.55. Heard as: "Ro-ro-roly a potion for your poundless
cream ... life is perp-a-brim": b d g heard as p t / br, "gently" lost.

**Reading.** The meter is wide open (0.31 vs 0.98) and names the fault: her voiced stops (d91).

**Heard.** Not a listening item (a meter).

**Trace.** `d89_bench.py --women`; `V2_BODY=female d89_bench.py today` (wavs under renders/d89/today).

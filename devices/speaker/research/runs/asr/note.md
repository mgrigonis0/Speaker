# asr — intelligibility meter (d33, 2026-11-20)

**Question.** Can a speech recogniser serve as a broad, repeatable intelligibility check of sung renders?

**Prediction.** Whisper (openai/whisper-small.en) recovers real men's singing almost perfectly and our renders less;
its errors should match the user's ear.

**Reading.** On NUS SAMF_read_09 (a man) the transcript is word-perfect. On the P11-era render of "sweet swans swim in
sweet wine" it heard "Sleeps run slim in sleep line" (the user's "sleet"); "Give me the moon and the cold night" ->
"gave me the n-n-n-n-the toad knife". Per-tag results: `<TAG>.json` (ref, hyp, word accuracy per line, mean).
`asr_suite.py` renders 14 lines (6 check lines + 8 new, phonetically varied, measured syllable timing on a simple
melody). Caveats: an ASR has a language model (it guesses words from context: a lenient listener for common phrases,
"Twinkle twinkle" / "Happy birthday" pass easily); compound splits ("sea shells" vs "seashells") count as errors.
Use it for differences between tags on the same suite, next to the user's ear, not as an absolute.

**Map.** none (a tool).

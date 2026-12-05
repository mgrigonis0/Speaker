# d90: her vowels in sung words vs the women's (female run, step 2)

**Question.** Her vowels other than a e i o u (ih, ah, er, the diphthongs) still use the man's shapes: are they off in
words, against VocalSet's women singing Row Row (CC BY 4.0)?

**Prediction.** Off like d84's were before fitting.

**Mechanism.** `d90_words.py`: F1-F3 at the middle of each syllable's note (the women; Annotated-VocalSet times) and at
the middle of our own vowel spans (target -> next consonant); per syllable, medians over the 9 women's versions.

**Tunnel check.** 1. Her vowels in words. 2. Postures, opening. 3. As sung. 4. All. 5. Clarity.

**Evidence** (`women.json`, `today.json`; log ratio ours / women F1, F2): within +-0.16 for gent, ly, down, stream, mer,
ri, life, but; off: is (ih) F1 582 vs 433 (+0.30: the men's opening rule opens it), "a" 791 vs 587 (+0.30: sung as ah,
the women sing a schwa), dream F1 281 vs 361 (-0.25), the F2 1426 vs 1989. (The first measure, on note middles, read
our n / t / l as vowels: our closing consonants take ~half of a short note.)

**Reading.** Her vowels in words are mostly right; not the clarity fault. Small fixes: ih with her opening ratio (as ii).

**Heard.** Not yet.

**Trace.** `d90_words.py women`; `V2_BODY=female d90_words.py ours today`.

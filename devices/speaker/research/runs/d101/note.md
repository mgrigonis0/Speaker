# d101: smarter darts: a Bayesian preference search, one A / B pair per round

**Question.** The user 05:34-05:37 on d100: four files is too many, the differences too small, "do something more
intelligent with this method". Which of her size and voice weight does the ear prefer?

**Prediction.** A preference near today's size and a little more weight (d94: "no good weight" when airy).

**Mechanism.** `d101_pref.py`: two audible numbers of hers, her size (V2_FEM_S, new in score.body_kw: both tract ratios
x s, 0.90-1.08; a 14.08 / 14.89 / 15.71 cm at 0.94 / 1.00 / 1.06) and her weight (w: her folds' rest gap x w, 0.5-1.5;
a's H1-H2 -3.8 / 1.7 / 6.6 dB at w 0.4 / 1.0 / 1.6). A Gaussian-process preference model (probit; better / same / worse,
"much" stronger) learns from every answer; B = the best optimistic guess at 2-4 just-noticeable steps from A (round d100:
smaller steps were inaudible); A = the best so far. One pair per round, man | woman on the same notes.

**Tunnel check.** 1. Her identity and weight. 2. Two numbers the ear hears. 3. By ear within physical ranges. 4. All her
sounds. 5. The user's three words.

**Evidence.** Round 1: A {size 1.0, weight 1.0}, B {size 0.972, weight 0.6}: "B better" (07:30). Round 2: A {0.972, 0.6}, B {0.909, 0.55}: "worse" (07:32). Round 3: A {'size': 0.972, 'weight': 0.6}, B {'size': 1.026, 'weight': 0.5}: "same" (07:33). Round 4: A {'size': 0.972, 'weight': 0.6}, B {'size': 1.026, 'weight': 0.65}: "same" (07:35) (`pref.json`).

**Reading.** Stopped after 4 rounds (the user 07:35: "same. okay, this is getting nowhere, we need good new audio of singing"). Best so far {size 0.972, weight 0.6} (round 1's B, preferred once; nothing beat it). Not default: no go asked. The ear cannot steer a body this far from real singers; the next lever is data.

**Heard.** The user 07:28: "pick shorter lines with words that can tell a lot about pronunciation, pick like 3 words with a lot of different letters": the line is now "bright jungle voices" (stops b t g, jh, v s z, ng, r l, ay oy, ah ih); round 1 re-rendered. Pending: `listen/p1_A.wav` | `listen/p1_B.wav`.

**Trace.** `d101_pref.py new` / `answer WORD`.

# Speaker — data sources (Phase R, 2026-11-03)

Plan: `plan-2026-11-03-model-first.md` §5. For each gap: what exists, whether this sandbox can reach it, its licence,
and what the model takes from it. **Status words:** *checked* = record or paper found and its metadata read;
*read* = the content we rely on was read; *not read* = exists, the numbers we need are not yet read.

## Sandbox reach (measured 2026-11-03)
- **Reachable from the shell:** zenodo.org (API + range reads: `tools/remote_zip.py` lists remote zips), github.com via
  git and api.github.com, pypi.org.
- **Blocked from the shell:** figshare.com, sail.usc.edu, datashare.ed.ac.uk, vocaltractlab.de, huggingface.co, osf.io,
  nature.com, doi.org. Their pages can be read with web fetch, but their data files cannot be downloaded. Allowing a host
  is a claude.ai setting (Settings → Capabilities) that only the user can change.
- **Installing third-party code** (e.g. `pip install VocalTractLab`) was refused by the session's safety check. It needs
  the user's explicit OK. **Update 2026-11-03 01:30:** user OK; backend built from source (`tools/vtl/README.md`).
- **Update 2026-11-03 01:35:** user allowed figshare.com, ndownloader.figshare.com, huggingface.co. **huggingface works**
  (GTSinger listed). **figshare file downloads do not:** download links answer 202 / 502 (a bot check); the official
  programmatic route `api.figshare.com` is still blocked. Not worked around. Needs `api.figshare.com` allowed, or the
  user downloads the files in a browser and attaches them.

## 1. Reference articulatory synthesiser
| Source | Access | Licence | What we take |
|---|---|---|---|
| **VocalTractLab 2.4** (Birkholz; manual dated 2025-12-05) | manual: web fetch (read). Source: `TUD-STKS/VocalTractLabBackend-dev`, `VocalTractLab-dev` on GitHub (reachable). Python wrapper `VocalTractLab` 0.5.8 on PyPI (needs torch, `vocaltractlab-cython`) | **GPL-3.0** | **Yardstick only:** render the same phrase / shapes and compare. **Our code is written from the papers**: copying GPL code would bind what we ship. Ships 3 speakers: JD2 (male, default), M01 (male), **W02 (female)**. 19 articulatory degrees of freedom (tongue root TRX/TRY, tongue sides TS1–3, velic opening VO in cm², …) |
| Birkholz 2013, *PLoS ONE* 8:e60603 (CV coarticulation) | PMC, open (checked) | CC BY | consonant target = weighted mix of 3 measured reference shapes (in /a i u/ context) + a coarticulation function; listeners recognised 82.4 % of consonants |
| Birkholz 2007 (Interspeech: target approximation, 3rd-order systems); Birkholz, Kröger & Neuschaefer-Rube 2011 (IEEE: EMA-fitted CV trajectories) | vocaltractlab.de / TU Dresden PDFs (checked) | paper | gesture dynamics: articulator = critically damped 3rd-order system chasing a target; jaw and constrictor commands start together; consonant targets do not depend on context or rate (fitted to EMA) |
| Birkholz 2005 (thesis), Birkholz, Jackèl & Kröger 2006 (ICASSP), Birkholz & Kröger 2006 (ISSP, MRI adaptation) | cited in manual; PDFs not yet fetched | paper | the geometric model itself: articulator geometry → 3D surface → area function |
| Birkholz & Kröger 2007 (ICPhS: vocal tract growth) | TU Dresden PDF (checked) | paper | rescales the adult model by age (1–20 y) and sex using Vorperian's growth data, region by region (not uniform scaling) |

## 2. Anatomy across people
| Source | Access | Licence | What we take |
|---|---|---|---|
| **Story, Vorperian, Bunton & Durtschi 2018**, JASA (age- and sex-dependent vocal tract model) | PMC5966313, open (checked) | paper | **length warping and cross-dimension scaling functions** by age and sex, applied to an adult model: the "anatomy that scales" in plan §7.1 |
| Vorperian et al. 2009 (JASA, PMC2669667), 2011 (JSLHR) | open (checked) | paper | oral and pharyngeal growth by sex: tract ~7–8 cm in infants to ~15 / 18 cm in adult women / men; sex differences in all segments except anterior cavity length |
| Fitch & Giedd 1999, JASA 106:1511 | cited (checked) | paper | tract length vs body size; no sex difference in length before puberty |
| Story, Titze & Hoffman 1996 (male), **1998 (female, 27 y: 10 vowels + /ɝ l/)**, Story 2008 (same male, 2002 scans) | JASA; PMC for 2008 (checked) | paper | measured area functions male + female: shape targets to check our articulator geometry against |
| **USC 75-Speaker Speech MRI** (Lim et al. 2021, *Sci Data* 8:187) | **figshare: blocked**. Annot-16 (phone alignment + articulator contours, 16 speakers) said to be on Zenodo: record not found yet | CC BY 4.0 | 40 F / 35 M, 18–59 y; rt-MRI + 3D volumes + T2 anatomy: articulator positions across many bodies. **Needs figshare allowed** |
| Dresden Vocal Tract Dataset (Birkholz et al. 2020, *Sci Data*) | host not yet found (likely figshare: blocked) | open (paper) | 22 German sounds, 1 male + 1 female, 3D-printable tracts with **measured transfer functions and flow**: a ground truth for our acoustic network |
| Ruthven et al. 2023, Zenodo 10046815 | **reachable** (22 MB) | CC BY 4.0 | 5 adults (2 F, 3 M) rt-MRI counting 1–10 with articulator segmentations: a small check on articulator speeds |
| Gully 2021 (Interspeech, geometric morphometrics), Zenodo 4946782 | reachable | CC BY 4.0 | how tract shape varies between people and what it does acoustically (supplement only) |

## 3. Articulator movement (speech)
| Source | Access | Licence | What we take |
|---|---|---|---|
| MOCHA-TIMIT (2 speakers, EMA incl. velum) | CSTR site: blocked | free non-commercial | — (only if allowed; Birkholz 2011 fits already summarise EMA trajectories) |
| mngu0 (1 male, EMA + MRI) | registration by e-mail; datashare blocked | free research | — |
| Haskins HPRC / EMA-IEEE (8 speakers, normal + fast) | host not checked | research | — |
| USC-TIMIT (10 speakers rt-MRI + 4 EMA) | sail.usc.edu: blocked | research | — |
| **Decision:** gesture dynamics come from the published fits (Birkholz 2007, 2011), checked on Ruthven 2023 (reachable). EMA corpora only if the published values prove not enough. |

## 4. Timing in real singing (the control: plan "measured control")
| Source | Access | Licence | What we take |
|---|---|---|---|
| **NUS-48E** (Duan et al. 2013, APSIPA): 12 singers, each 4 songs **sung and read**, phone-level time labels (25,474 sung phones) | **Zenodo 19595152 reachable** (1.08 GB; listed: 12 singer folders × sing/read × 4 wav + 4 txt) | **Provenance caution:** a 2026 re-upload with no named creator, labelled CC BY 4.0; the original was distributed by NUS for research. We use it **for measurement only** (statistics, not shipped audio) | sung vs spoken **consonant and glide durations**, by phone and position, across 12 singers (female singers held out). NHSS authors warn manual phone boundaries in singing may be unreliable: check a sample by eye |
| **VocalSet** (Wilkins et al. 2018) + **Annotated VocalSet** (Faghih & Timoney 2022, Zenodo 7061507, 0.41 GB) | reachable (already used) | CC BY 4.0 | the 9 male + **female "row" lines** (f1–f9 present): the held-out group. The annotations give note onsets/offsets, F0 contours and lyrics, **not phonemes**: phone segmentation is ours (Phase M) |
| GTSinger (NeurIPS 2024; 20 singers, phoneme alignment, 6 techniques, paired speech) | **huggingface: reachable** (`GTSinger/GTSinger`; English: EN-Alto-1, EN-Alto-2, EN-Tenor-1) | **CC BY-NC-SA 4.0** + an indemnity clause in `dataset_license.md` | measurement only (statistics, nothing shipped): extra sung English phone timing (3 singers) and technique labels (breathy, falsetto, pharyngeal, mixed) for stage D |
| McCrea & Morris 2007 (J Voice: VOT in trained singers); Falk et al. 2016 (VOT and stop gaps shorter in singing) | abstracts (read) | paper | in singing /p/ VOT is shorter than in speech and /b/ VOT longer; stop gaps shorter |
| **Vurma et al. 2025**, JASA (voiced consonant duration vs recognition in sung VC/CV) | open PDF (checked) | paper | how long a sung voiced consonant must be to be recognised: **directly our "r barely heard" problem** |

## 5. Singers' technique (separate from anatomy)
| Source | Access | Licence | What we take |
|---|---|---|---|
| **Mainka et al. 2015**, *PLoS ONE* (10.1371/journal.pone.0132241) + **data on Zenodo 4954817** | **reachable** (13 subject zips × ~11 MB: 3D MRI TIFF stacks, 5 vowels × speech-like / singing; LTAS PDF) | **CC0** | measured epilarynx and hypopharynx change from speech to singing in 13 male singing students: **replaces our fitted `articulate.LOWER`** with a measured technique change |
| Echternach et al. 2008–2011 (rt-MRI of tenors, altos, female registers) | abstracts (read) | paper | register changes: falsetto = larynx up, tongue dorsum up (tenors); larynx height rises with pitch; lip opening grows with pitch |
| Köberlein, Birkholz et al. 2021 JASA (sopranos, dynamic 3D MRI) | vocaltractlab.de PDF (checked) | paper | high-pitch resonance strategies (female, later) |
| Sundberg 1974, JASA 55:838 | cited (checked) | paper | singer's formant = clustering of F3–F5 near 3 kHz set by pharynx / epilarynx / piriform area ratios |
| Titze & Story 1997, JASA 101:2234 | abstract (read) | paper | narrow epilarynx makes the ring and lowers threshold pressure (source–tract interaction) |
| **Zhang 2023 / UCLA 2025 JASA (epilaryngeal constriction)** | open PDF (checked) | paper | **counterpoint:** epilarynx effect on the *source* is small; the gain is mainly tract acoustics. Matters for our weak ring (plan §9) |

## 6. Consonant acoustics (validation targets)
| Source | Access | Licence | What we take |
|---|---|---|---|
| Jongman, Wayland & Wong 2000, JASA 108:1252 | publisher only (Scitation); KU repository has no PDF | paper | **not read**: spectral peak, moments, noise duration and level for 8 English fricatives. Earlier working paper (Zenodo 3733338, static cues) is reachable: read it instead |
| Wilde 1995 (ICPhS, fricative amplitudes) | open (already used) | paper | normalised amplitude above 2 kHz, strident vs non-strident |
| Stevens 1998, *Acoustic Phonetics* | book | — | noise source ∝ U³A^−2.5: **confirmed second-hand** (Krane / Zhang 2002 JASA cites it); critical Reynolds number value (our 1800) **still unverified** |
| Fujimura 1962, JASA 34:1865 | cited (checked) | paper | /m/ zero ≈ 1.1 kHz, rising as closure moves back; second zero ≈ 3× the first (secondary source: KARMA paper). Primary tables **not read** |

## 7. Unverified primaries from Routine 1 (2026-11-03)
| Claim | Now |
|---|---|
| Stevens U³A^−2.5 | confirmed second-hand; Re_c value unverified |
| Löfqvist & Yoshioka 1980, JASA 68:792 | exists (title, journal checked); one ballistic open–close glottal gesture per voiceless obstruent group, two peaks at word boundaries (Löfqvist's own summaries). **Timing numbers not read** |
| Sundberg 1974 / Titze & Story 1997 | exist; claims as used match the abstracts / citing papers; Zhang 2023 disagrees on the source part |
| Mainka 2015 | confirmed, with the raw data (CC0) |
| Fujimura nasal zeros | exists; values second-hand only |
| Remez et al. 1981, *Science* 212:947 | confirmed: listeners identified a three-tone sine replica of a sentence |
| Espy-Wilson 1992 (/r/), Kahn 1976 / Selkirk 1982 | not checked this round |

## What this changes in the plan
1. **Phase M has a phone-labelled sung corpus:** NUS-48E (sung + read by the same singers) gives measured consonant
   and glide durations; VocalSet female "row" lines are the held-out group. No hand-picked holds remain necessary.
2. **Technique is measured, not fitted:** Mainka's 13 singers (CC0 MRI, speech vs singing) replace `articulate.LOWER`.
3. **Anatomy scaling has a published recipe:** Story et al. 2018 (length warping and cross-dimension scaling by age
   and sex). Female check: Story 1998 area functions and VocalSet female singers.
4. **Gestures from published EMA fits** (Birkholz 2007/2011); no EMA download needed for G.
5. **Yardstick:** VocalTractLab (incl. its female speaker W02) — needs the user's OK to install GPL code (run only).
6. **Blocked but useful:** USC 75-speaker (figshare), Dresden Vocal Tract Dataset, GTSinger (huggingface). Allowing
   figshare + huggingface would add many-body anatomy, a measured-acoustics ground truth and technique labels.

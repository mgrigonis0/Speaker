# What is inside the Speaker render bundle

Everything runs on this computer; nothing connects to the internet.

| Part | Licence | Note |
|---|---|---|
| Speaker model (`model/prototype`, `model/renders`, `model/research`) | the repository's own | |
| Python (python-build-standalone build of CPython) | PSF | |
| numpy, scipy, numba, llvmlite, pandas | BSD | |
| matplotlib | matplotlib (PSF-style) | used only for geometry, never draws |
| openpyxl | MIT | |
| cmudict (CMU Pronouncing Dictionary) | BSD-2 | word pronunciations |
| praat-parselmouth (Praat) | **GPL v3** | the ear's pitch tracker (`score.ear`). Private prototype only: before the device is given to anyone else, replace it with our own implementation of the published method (Boersma 1993), or release under the GPL. |
| MRI masks (`model/data/ruthven`) | CC BY 4.0 | Ruthven, M., Peplinski, A. M., Adams, D. M., King, A. P., Miquel, M. E. (2023). Real-time speech MRI datasets with corresponding articulator ground-truth segmentations. Scientific Data 10, 860. Zenodo 10046815. |

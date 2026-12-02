# What is inside Speaker, and whose it is

Everything runs on this computer; nothing connects to the internet.

Speaker's own code (the model in `model/prototype`, the device's scripts, the `speaker~` external) is the author's.
Nothing in the device is under the GPL or another licence that would require Speaker's own code to be published.
The parts below are by others. Their licences allow shipping them inside a closed, sold program; they ask only that
their copyright notices travel with them, which this file and the licence files inside the folders do.

| Part | By | Licence | Where its notice is |
|---|---|---|---|
| Python (python-build-standalone build of CPython) | Python Software Foundation | PSF License | `python/lib/python3.*/LICENSE.txt` |
| numpy | NumPy Developers | BSD-3 | `python/lib/python3.*/site-packages/numpy-*.dist-info/` |
| scipy | SciPy Developers | BSD-3 | `python/lib/python3.*/site-packages/scipy-*.dist-info/` |
| numba, llvmlite (with LLVM) | Anaconda, Inc. and others; LLVM Project | BSD-2; LLVM: Apache-2.0 with LLVM exception | their `*.dist-info/` folders |
| The CMU Pronouncing Dictionary (word pronunciations) | Carnegie Mellon University | BSD-2 | `model/prototype/data/cmudict/LICENSE` |
| MRI masks (`model/data/ruthven`): the body's shapes and the head drawing | Ruthven, M., Peplinski, A. M., Adams, D. M., King, A. P., Miquel, M. E. | CC BY 4.0 | this line: Real-time speech MRI datasets with corresponding articulator ground-truth segmentations. Scientific Data 10, 860 (2023). Zenodo 10046815. |
| Max SDK headers (`speaker~` is built with them) | Cycling '74 | MIT | below |

The pitch tracker of the render's ear (`model/prototype/pitch_ac.py`) is Speaker's own code, written from the
published method: Boersma, P. (1993), Accurate short-term analysis of the fundamental frequency and the
harmonics-to-noise ratio of a sampled sound, IFA Proceedings 17, 97-110.

## Max SDK (MIT), as in max-sdk-base's LICENSE.md

Copyright (c) 2021, Cycling '74.
All rights reserved.

The software to which this license pertains is the Max SDK that consists of the C language header files and source code examples contained within this archive.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

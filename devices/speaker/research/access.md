# Speaker — web access the sandbox needs (2026-11-03)

Hosts are allowed on claude.ai → **Settings → Capabilities** (only the user can change this). Check reach in a new
sandbox with: `for u in <host>; do curl -s -o /dev/null -w "%{http_code} $u\n" -m 15 https://$u; done`.

## Allowed by the user, in use (keep)
| Host | For |
|---|---|
| zenodo.org | NUS-48E, VocalSet, Annotated VocalSet, Ruthven rt-MRI masks, Mainka MRI, Gully 2021 (range reads via `tools/remote_zip.py`) |
| github.com, api.github.com, raw.githubusercontent.com | repo, VocalTractLab backend source (`TUD-STKS/VocalTractLabBackend-dev`), TBCM area functions |
| pypi.org, files.pythonhosted.org | Python packages (allowed by default) |
| huggingface.co | GTSinger labels (API + resolve) |
| figshare.com, ndownloader.figshare.com, api.figshare.com | USC 75-speaker MRI, Dresden Vocal Tract Dataset (file listing works) |

| s3-eu-west-1.amazonaws.com | figshare file downloads (Dresden Vocal Tract Dataset, USC 75-speaker) — allowed 2026-11-03 |
| cas-bridge.xethub.hf.co, cas-server.xethub.hf.co, us.aws.cdn.hf.co | huggingface large files (Whisper model for the word judge; GTSinger audio) — allowed 2026-11-03 |

## Still needed — please allow (older list; the hosts above are now allowed)
| Host | Why | Unlocks |
|---|---|---|
| **s3-eu-west-1.amazonaws.com** | every figshare file download redirects there (signed link, 10 s expiry) | **Dresden Vocal Tract Dataset** (CC0, 1.1 GB: male + female 3D tracts, midsagittal + areas + measured acoustics) — the fix for G-a.2 / G-a.3; USC 75-speaker anatomy (T2w 2.5 GB, rt-MRI video 2.6 GB) |
| **cas-bridge.xethub.hf.co** (and/or `cdn-lfs.huggingface.co`, `cdn-lfs-us-1.hf.co`) | huggingface serves large files (wav) from its storage hosts; tunnel refused (403) | GTSinger audio (label check; currently labels only) |

## Useful, optional
| Host | Why |
|---|---|
| www.vocaltractlab.de / vocaltractlab.de | full VTL download (has the female speaker W02, M01); manual already read |
| sail.usc.edu | USC-TIMIT / 75-speaker companion pages |
| datashare.ed.ac.uk, www.cstr.ed.ac.uk | mngu0 / MOCHA-TIMIT EMA (non-commercial; probably not needed) |
| osf.io, archive.org, doi.org | general resolvers |

## Web pages (fetch tool, not the sandbox shell)
- pmc.ncbi.nlm.nih.gov sometimes answers with a reCAPTCHA (seen for Vorperian 2009, PMC2669667). Story, Vorperian et
  al. 2018 (age / sex vocal-tract scaling, **needed for G-a.3**): try PMC5966313 or the Arizona PDF
  `sites.arizona.edu/sapl/files/2023/10/Story_Vorperian_etal_2018-1.pdf`.
- New URLs need the user's approval in the chat when first fetched.

## Not to work around
figshare's browser bot check (202 / 502 on direct download links) — use api.figshare.com + the S3 host instead.

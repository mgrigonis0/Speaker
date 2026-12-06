# Credit lines kept aside (not shown anywhere in the device)

User, 2026-12-03 21:55: "keep the credit lines seperately somewhere, In case we need them, but dont chunk them In
anywhere visible yet, just make note In case we need It."

Not in INSTALL.md, LICENSES.md, the panel or the bundle until the user says so.

## VOIONE Singing CC (dropped, not used)
- Dataset: https://huggingface.co/datasets/Helix000/voione-singing-cc (gated: access needs the user's Hugging Face
  account). Licences are per clip; only the CC BY clips (about 6,800 of 31,190) are used, NC / SA clips never.
- Each clip's JSON names its original artist and ccMixter source page. When the clips are downloaded, the full list
  (clip id, artist, title, source page, licence, credit string) goes to `voione_credits.csv` next to this file.
- Status: dropped 2026-12-03 22:42 (access needs the owner's manual approval; user: "then drop It"). Nothing
  downloaded, nothing used. Clip counts usable had it come: CC BY 3.0 6,792, CC BY 529, CC BY 4.0 500, CC0 259.

## Already in use
- VocalSet (CC BY 4.0): Wilkins, Seetharaman, Wahl & Pardo (2018), Zenodo 1442513. Used for d74-d76.

- Annotated-VocalSet (Zenodo record 7061507), CC BY 4.0: note and lyric annotations of VocalSet. Credit: the Annotated VocalSet authors, https://zenodo.org/records/7061507 (exact author line to copy from the record when needed).

- LM-SSD: S. Schwär, M. Krause, M. Fast, S. Rosenzweig, F. Scherbaum, M. Müller, "A Dataset of Larynx Microphone Recordings for Singing Voice Reconstruction", TISMIR 7(1), 2024; Zenodo 20287765; CC BY 4.0.
- AlbumDB: T. McKenzie, E. Moliner, A. Wright, "A multitrack dataset of a ten-song album with stereo and immersive 7.1.4 masters", AES 160th Convention, 2026; album "Extraordinary" by Tom McKenzie; Zenodo 19683001; CC BY 4.0.

# Credit lines kept aside (not shown anywhere in the device)

User, 2026-12-03 21:55: "keep the credit lines seperately somewhere, In case we need them, but dont chunk them In
anywhere visible yet, just make note In case we need It."

Not in INSTALL.md, LICENSES.md, the panel or the bundle until the user says so.

## VOIONE Singing CC (training source, CC BY clips only)
- Dataset: https://huggingface.co/datasets/Helix000/voione-singing-cc (gated: access needs the user's Hugging Face
  account). Licences are per clip; only the CC BY clips (about 6,800 of 31,190) are used, NC / SA clips never.
- Each clip's JSON names its original artist and ccMixter source page. When the clips are downloaded, the full list
  (clip id, artist, title, source page, licence, credit string) goes to `voione_credits.csv` next to this file.
- Status: not downloaded yet.

## Already in use
- VocalSet (CC BY 4.0): Wilkins, Seetharaman, Wahl & Pardo (2018), Zenodo 1442513. Used for d74-d76.

#!/bin/sh
# Rebuild the listening-and-measuring workspace on a fresh cloud machine (Debian / Ubuntu, x86-64, about 9 GB, 10 minutes).
# Nothing here is needed to build or play the device: only for research/runs/lr8 and wd1. Safe to run again: finished parts are skipped.
#   sh tools/setup_cloud.sh        (from devices/speaker)
# Hosts: huggingface.co (+ its cdn), conda.anaconda.org, pypi.org, github.com. zenodo.org is not needed.
set -e
H=$(cd "$(dirname "$0")/.." && pwd); D=/home/claude/data; mkdir -p $D/m/wh $D/m/w2v $D/m/wavlm $D/vsq $D/vsrow $D/d105 $D/scr /tmp/log
CA=${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}; [ -f /root/.ccr/ca-bundle.crt ] && CA=/root/.ccr/ca-bundle.crt; export SSL_CERT_FILE=$CA
get() { [ -s "$1" ] || { curl -fsSL -o "$1.part" "$2" && mv "$1.part" "$1"; }; }
# 1. system python: renders
python3 -c "import numba, scipy, soundfile, cmudict, pyarrow" 2>/dev/null || python3 -m pip install -q --break-system-packages numba scipy soundfile cmudict pyarrow matplotlib
# 2. the fast core (git-ignored)
[ -f "$H/prototype/libspkcore.so" ] || g++ -std=c++17 -O3 -fno-math-errno -shared -fPIC -o "$H/prototype/libspkcore.so" "$H/source/projects/spkcore/spkcore.cpp"
# 3. second python, for the recognisers (conda-forge's cpu torch: PyPI's is many times slower to fetch)
if [ ! -x /opt/mm/env/bin/python ]; then
  mkdir -p /opt/mm/bin; get /opt/mm/bin/micromamba https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64; chmod +x /opt/mm/bin/micromamba
  MAMBA_ROOT_PREFIX=/opt/mm/root /opt/mm/bin/micromamba create -y -q -p /opt/mm/env --override-channels -c conda-forge python=3.12 "pytorch=*=cpu*" transformers numba scipy pysoundfile
  /opt/mm/env/bin/python -m pip install -q "setuptools<80" cmudict pyworld praat-parselmouth matplotlib
fi
# 4. models: Whisper small.en (words), wav2vec2 espeak (sounds, alignment), WavLM large (likeness to real singers)
HF=https://huggingface.co
for f in added_tokens.json config.json generation_config.json merges.txt model.safetensors normalizer.json preprocessor_config.json special_tokens_map.json tokenizer_config.json tokenizer.json vocab.json; do get $D/m/wh/$f $HF/openai/whisper-small.en/resolve/main/$f; done
for f in config.json preprocessor_config.json pytorch_model.bin special_tokens_map.json tokenizer_config.json vocab.json; do get $D/m/w2v/$f $HF/facebook/wav2vec2-lv-60-espeak-cv-ft/resolve/main/$f; done
for f in config.json preprocessor_config.json pytorch_model.bin; do get $D/m/wavlm/$f $HF/microsoft/wavlm-large/resolve/main/$f; done
# 5. VocalSet (CC BY 4.0), the 20 singers' "Row, row, row your boat"
for i in 0 1 2 3 4 5; do get $D/vsq/p$i.parquet $HF/datasets/Bill13579/vocalset-mirror/resolve/refs%2Fconvert%2Fparquet/default/train/000$i.parquet; done
python3 -I "$H/tools/setup_rows.py" $D
# 6. alignments of those takes (about 2 minutes)
[ "$(ls $D/d105 | wc -l)" -ge 20 ] || (cd "$H/research/runs/lr8" && /opt/mm/env/bin/python align_local.py straight)
# 7. the comparison set for near.py: 24 more takes per voice turned into WavLM features (about 5 minutes; near.py builds its own caches at first use)
(cd "$H/research/runs/wd1" && for x in female male; do [ -n "$(ls $D/near24_$x* 2>/dev/null)" ] || OMP_NUM_THREADS=4 /opt/mm/env/bin/python near_more.py $x; done)
echo "ready. For the word scores: export ASR_MODEL=$D/m/wh"
echo "searches only: a core about 25 % faster, for this machine only (same sound, -169 dB):"
echo "  g++ -std=c++17 -O3 -ffast-math -march=native -fno-finite-math-only -shared -fPIC -o $H/prototype/libspkcore.so $H/source/projects/spkcore/spkcore.cpp"


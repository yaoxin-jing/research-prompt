#!/usr/bin/env bash
# Set up offline voice cloning and denoising for narration (record_voice.sh, clean_voice.sh,
# clone_voice.sh), once per machine: two venvs and two models, about 5.3 GB, outside the
# repository in ${EXPLAINER_VIDEO_HOME:-~/.cache/explainer-video}. Safe to re-run: it skips what is there.
#
# Needs uv, curl, unzip, ffmpeg, bubblewrap (the tools run sandboxed, without network) and, to
# record, PipeWire's pw-record. Packages install from wheels only, so nothing is built or run here.
set -euo pipefail

HOME_DIR="${EXPLAINER_VIDEO_HOME:-$HOME/.cache/explainer-video}"
HUB="https://huggingface.co"
for tool in uv curl unzip ffmpeg bwrap; do
  command -v "$tool" >/dev/null || { echo "missing: $tool" >&2; exit 1; }
done
fetch() { [ -s "$2" ] || curl -sSL -o "$2" "$1"; }

# Cloning: Chatterbox Multilingual (Resemble AI, MIT) at a pinned commit, with its Portugal
# Portuguese checkpoint. setuptools below 81 still ships pkg_resources, which its watermarker
# imports. spacy-pkuseg is left out: it downloads a Chinese model when the tokenizer starts.
clone="$HOME_DIR/venv-clone"
[ -x "$clone/bin/python" ] || uv venv --python 3.12 "$clone"
VIRTUAL_ENV="$clone" uv pip install --python "$clone/bin/python" --only-binary :all: --torch-backend cpu \
  "numpy>=1.24,<2" librosa==0.11.0 s3tokenizer torch==2.6.0 torchaudio==2.6.0 transformers==5.2.0 \
  diffusers==0.29.0 "resemble-perth>=1.0.0" conformer==0.3.2 safetensors==0.5.3 pykakasi==2.3.0 pyloudnorm \
  omegaconf soundfile "setuptools<81" >/dev/null
VIRTUAL_ENV="$clone" uv pip install --python "$clone/bin/python" --no-deps \
  "chatterbox-tts @ https://github.com/resemble-ai/chatterbox/archive/ab55923c27757c90cfcc407baa57dc25a7d25217.tar.gz" >/dev/null
voice="$HOME_DIR/models/chatterbox-pt-pt"; mkdir -p "$voice"
fetch "$HUB/ResembleAI/chatterbox/resolve/main/ve.pt" "$voice/ve.pt"
fetch "$HUB/ResembleAI/Chatterbox-Multilingual-pt-pt/resolve/main/grapheme_mtl_merged_expanded_v1.json" \
  "$voice/grapheme_mtl_merged_expanded_v1.json"
fetch "$HUB/ResembleAI/Chatterbox-Multilingual-pt-pt/resolve/main/s3gen_v3.pt" "$voice/s3gen.pt"  # the name the loader reads
fetch "$HUB/ResembleAI/Chatterbox-Multilingual-pt-pt/resolve/main/t3_pt_pt.safetensors" "$voice/t3_pt_pt.safetensors"
echo "547c6e734908621badc806f5b56d773f05271b4ae653ae448c5d068e94de12db  $voice/t3_pt_pt.safetensors" | sha256sum -c --quiet

# Denoising: DeepFilterNet 3. Its last release has wheels up to Python 3.11 and needs torch 2.1.
denoise="$HOME_DIR/venv-denoise"
[ -x "$denoise/bin/python" ] || uv venv --python 3.11 "$denoise"
VIRTUAL_ENV="$denoise" uv pip install --python "$denoise/bin/python" --only-binary :all: --torch-backend cpu \
  torch==2.1.2 torchaudio==2.1.2 deepfilternet==0.5.6 soundfile >/dev/null
filter="$HOME_DIR/models/deepfilternet3"; mkdir -p "$filter"
if [ ! -s "$filter/DeepFilterNet3/config.ini" ]; then
  curl -sSL -o "$filter/model.zip" https://github.com/Rikorose/DeepFilterNet/raw/main/models/DeepFilterNet3.zip
  unzip -q -o "$filter/model.zip" -d "$filter" && rm "$filter/model.zip"
fi

echo "voice cloning: $clone, $voice"
echo "denoising:     $denoise, $filter"

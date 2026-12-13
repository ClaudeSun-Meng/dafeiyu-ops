#!/usr/bin/env bash
# IndexTTS 2.5：Python3.11 venv + 依赖 + torch 2.8 cu126
set -u
PY311="/d/AI/Python311/python.exe"
VENV="/d/AI/IndexTTS-2.5-venv311"
LOG="/d/AI/IndexTTS-2.5-src/install311.log"
TMP="/d/AI/IndexTTS-2.5-src/wheels"
: > "$LOG"
mkdir -p "$TMP"
MIRROR="https://pypi.tuna.tsinghua.edu.cn/simple"

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "$LOG"; }

if [ ! -f "$VENV/Scripts/python.exe" ]; then
  log "=== 建 venv（3.11）==="
  "$PY311" -m venv "$VENV" 2>&1 | tail -2 | tee -a "$LOG"
else
  log "venv 已存在"
fi
VPY="$VENV/Scripts/python.exe"
"$VPY" --version 2>&1 | tee -a "$LOG"

log "=== pip upgrade ==="
"$VPY" -m pip install -q -i "$MIRROR" --upgrade pip 2>&1 | tail -1 | tee -a "$LOG"

log "=== 下载 torch 2.8.0+cu126 wheel（阿里，2.9GB）==="
WHL="torch-2.8.0+cu126-cp311-cp311-win_amd64.whl"
if [ ! -s "$TMP/$WHL" ]; then
  curl -L -C - --retry 5 --retry-delay 5 -m 3600 -s -o "$TMP/$WHL" \
    "https://mirrors.aliyun.com/pytorch-wheels/cu126/$WHL"
fi
log "torch wheel: $(du -h "$TMP/$WHL" 2>/dev/null | cut -f1)"

log "=== 安装 torch（--no-deps）==="
"$VPY" -m pip install --no-deps "$TMP/$WHL" 2>&1 | tail -3 | tee -a "$LOG"

log "=== torchaudio 2.8.0+cu126 ==="
WHLA="torchaudio-2.8.0+cu126-cp311-cp311-win_amd64.whl"
if [ ! -s "$TMP/$WHLA" ]; then
  curl -L -C - --retry 5 --retry-delay 5 -m 1800 -s -o "$TMP/$WHLA" \
    "https://mirrors.aliyun.com/pytorch-wheels/cu126/$WHLA"
fi
"$VPY" -m pip install --no-deps "$TMP/$WHLA" 2>&1 | tail -2 | tee -a "$LOG"

log "=== 装其余依赖（按 pyproject）==="
"$VPY" -m pip install -i "$MIRROR" \
  "accelerate==1.8.1" "cn2an==0.5.22" "cython==3.0.7" "descript-audiotools==0.7.2" \
  "einops>=0.8.1" "ffmpeg-python==0.2.0" "fugashi>=1.2.0" "unidic-lite>=1.0.0" \
  "g2p-en==2.1.0" "jieba==0.42.1" "json5==0.10.0" "librosa==0.10.2.post1" \
  "matplotlib==3.10.0" "modelscope==1.27.0" "munch==4.0.0" "numba==0.63.0" \
  "numpy==2.2.6" "omegaconf>=2.3.0" "opencv-python==4.9.0.80" "pandas==2.3.2" \
  "safetensors==0.5.2" "sentencepiece>=0.2.1" "textstat>=0.7.10" "tokenizers==0.21.0" \
  "requests>=2.28" "tqdm>=4.67.1" "transformers==4.52.1" "openai-whisper>=20231117" \
  "wetext>=0.0.9" "gradio" "soundfile" "scipy" 2>&1 | tail -5 | tee -a "$LOG"

log "=== 验证 ==="
"$VPY" -c "import torch; print('torch', torch.__version__, '| cuda', torch.cuda.is_available(), '|', torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')" 2>&1 | tee -a "$LOG"
log "=== install done ==="

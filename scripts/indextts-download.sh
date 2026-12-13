#!/usr/bin/env bash
# IndexTTS 2.5 下载器：模型（ModelScope ~5.9MB/s）+ 源码 zip
set -u
MODEL_DIR="/d/AI/IndexTTS-2.5-model"
SRC_DIR="/d/AI/IndexTTS-2.5-src"
LOG="/d/AI/IndexTTS-2.5-src/download.log"
mkdir -p "$MODEL_DIR" "$SRC_DIR"
: > "$LOG"

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "$LOG"; }

BASE="https://modelscope.cn/models/IndexTeam/IndexTTS-2.5/resolve/master"

# 文件清单（小文件先下，大文件后下，便于快速验证）
FILES=(
  ".gitattributes"
  "LICENSE"
  "README.md"
  "config.yaml"
  "configuration.json"
  "feat1.pt"
  "feat2.pt"
  "wav2vec2bert_stats.pt"
  "multilingual_zh_ja_yue_char_del.tiktoken"
  "qwen0.6bemo4-merge/Modelfile"
  "qwen0.6bemo4-merge/added_tokens.json"
  "qwen0.6bemo4-merge/chat_template.jinja"
  "qwen0.6bemo4-merge/config.json"
  "qwen0.6bemo4-merge/generation_config.json"
  "qwen0.6bemo4-merge/merges.txt"
  "qwen0.6bemo4-merge/special_tokens_map.json"
  "qwen0.6bemo4-merge/tokenizer_config.json"
  "qwen0.6bemo4-merge/vocab.json"
  "qwen0.6bemo4-merge/tokenizer.json"
  "s2mel.pth"
  "codec.pth"
  "qwen0.6bemo4-merge/model.safetensors"
  "gpt.pth"
)

log "=== 开始下载模型（${#FILES[@]} 个文件）==="
FAILED=()
for f in "${FILES[@]}"; do
  out="$MODEL_DIR/$f"
  mkdir -p "$(dirname "$out")"
  if [ -s "$out" ]; then
    log "跳过已存在: $f ($(du -h "$out" | cut -f1))"
    continue
  fi
  log "下载: $f"
  if curl -L -C - --retry 3 --retry-delay 3 -m 1800 -s -o "$out" "$BASE/$f"; then
    log "完成: $f ($(du -h "$out" | cut -f1))"
  else
    log "失败: $f"
    FAILED+=("$f")
  fi
done

log "=== 下载源码 zip ==="
if [ ! -s "$SRC_DIR/indextts-main.zip" ]; then
  curl -L -C - --retry 3 --retry-delay 3 -m 1800 -s -o "$SRC_DIR/indextts-main.zip" \
    "https://codeload.github.com/index-tts/index-tts/zip/refs/heads/main" \
    && log "源码 zip 完成 ($(du -h "$SRC_DIR/indextts-main.zip" | cut -f1))" \
    || log "源码 zip 失败"
fi

log "=== 完成。失败项: ${FAILED[*]:-none} ==="

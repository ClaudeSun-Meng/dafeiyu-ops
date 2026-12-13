#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IndexTTS 2.5 零样本试听：用大肥鱼素材克隆"""
import os
import sys
import traceback

os.environ['HF_HUB_CACHE'] = r'D:\AI\IndexTTS-2.5-model\hf_cache'
os.environ['MODELSCOPE_CACHE'] = r'D:\AI\IndexTTS-2.5-model\ms_cache'
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
sys.path.insert(0, r'D:\AI\IndexTTS-2.5-src\index-tts-main')

MODEL_DIR = r'D:\AI\IndexTTS-2.5-model'
REF = r'D:\AI\IndexTTS-2.5-test\ref\0000_日常.wav'
TEXT_FILE = r'D:\AI\IndexTTS-2.5-test\test_text.txt'
OUT = r'D:\AI\IndexTTS-2.5-test\indextts_out.wav'

print('=== import ===', flush=True)
from indextts.infer_v2_5 import IndexTTS2

print('=== load model ===', flush=True)
tts = IndexTTS2(
    cfg_path=os.path.join(MODEL_DIR, 'config.yaml'),
    model_dir=MODEL_DIR,
    use_bf16=True,
)

text = open(TEXT_FILE, encoding='utf-8').read().strip()
print('=== infer ===', flush=True)
print('ref:', REF)
print('text:', text)

try:
    tts.infer(REF, text, OUT, lang='zh')
    print('=== OK ===', OUT, os.path.getsize(OUT), 'bytes', flush=True)
except Exception:
    print('=== FAIL ===', flush=True)
    traceback.print_exc()

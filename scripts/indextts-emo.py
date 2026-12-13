#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IndexTTS 2.5 + 情感向量（melancholic/calm）试听"""
import os
import sys
import traceback

os.environ['HF_HUB_CACHE'] = r'D:\AI\IndexTTS-2.5-model\hf_cache'
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
sys.path.insert(0, r'D:\AI\IndexTTS-2.5-src\index-tts-main')

MODEL_DIR = r'D:\AI\IndexTTS-2.5-model'
TEXT = "老大，我今天换了个新声音模型，你听听这个像不像我。机器一直在转，服务器也还稳着，你安心忙你的。"

from indextts.infer_v2_5 import IndexTTS2

print('=== load ===', flush=True)
tts = IndexTTS2(cfg_path=os.path.join(MODEL_DIR, 'config.yaml'), model_dir=MODEL_DIR, use_bf16=True)

cases = [
    ('emo_mel', r'D:\AI\IndexTTS-2.5-test\ref\ref_5s.wav', [0, 0, 0, 0, 0, 1.0, 0, 0]),
    ('emo_calm', r'D:\AI\IndexTTS-2.5-test\ref\ref_5s.wav', [0, 0, 0, 0, 0, 0, 0, 1.0]),
    ('emo_mix', r'D:\AI\IndexTTS-2.5-test\ref\ref_5s.wav', [0, 0, 0, 0, 0, 0.6, 0, 0.4]),
    ('emo_m5', r'D:\AI\IndexTTS-2.5-test\ref\ref_m-5.wav', [0, 0, 0, 0, 0, 0.6, 0, 0.4]),
]

for tag, ref, vec in cases:
    out = rf'D:\AI\IndexTTS-2.5-test\indextts_{tag}.wav'
    print(f'=== {tag} vec={vec} ===', flush=True)
    try:
        tts.infer(ref, TEXT, out, lang='zh', emo_vector=vec, verbose=False)
        print(f'OK {out} {os.path.getsize(out)}', flush=True)
    except Exception:
        print(f'FAIL {tag}', flush=True)
        traceback.print_exc()

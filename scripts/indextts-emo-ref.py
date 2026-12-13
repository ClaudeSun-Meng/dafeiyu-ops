#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IndexTTS 2.5：大肥鱼音色 + 丹瑾情感参考（音色/情感分离）"""
import os, sys, traceback
os.environ['HF_HUB_CACHE'] = r'D:\AI\IndexTTS-2.5-model\hf_cache'
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
sys.path.insert(0, r'D:\AI\IndexTTS-2.5-src\index-tts-main')

MODEL_DIR = r'D:\AI\IndexTTS-2.5-model'
TEXT = "老大，我今天换了个新声音模型，你听听这个像不像我。机器一直在转，服务器也还稳着，你安心忙你的。"

from indextts.infer_v2_5 import IndexTTS2
print('=== load ===', flush=True)
tts = IndexTTS2(cfg_path=os.path.join(MODEL_DIR, 'config.yaml'), model_dir=MODEL_DIR, use_bf16=True)

SPK = r'D:\AI\IndexTTS-2.5-test\ref\ref_5s.wav'   # 大肥鱼音色
EMO = r'D:\AI\daniya\ref_5s.wav'                   # 丹瑾情感（低沉）

cases = [
    ('emo_ref_a06', EMO, 0.6),
    ('emo_ref_a10', EMO, 1.0),
]
for tag, emo, alpha in cases:
    out = rf'D:\AI\IndexTTS-2.5-test\indextts_{tag}.wav'
    print(f'=== {tag} alpha={alpha} ===', flush=True)
    try:
        tts.infer(SPK, TEXT, out, lang='zh', emo_audio_prompt=emo, emo_alpha=alpha, verbose=False)
        print('OK', out, os.path.getsize(out), flush=True)
    except Exception:
        print('FAIL', tag, flush=True)
        traceback.print_exc()

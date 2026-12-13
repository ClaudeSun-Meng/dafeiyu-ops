#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S3 自蒸馏：用低音参考(+降调) + 现有 230 句文本，批量合成低音语料。
用途：作为 s2 二轮训练数据（音色=220-260Hz），绕开素材本身 339Hz 的问题。
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error

API = "http://127.0.0.1:9886/tts"
LIST = r'D:\GPT-SoVITS\train-data\dafeiyu\dafeiyu.list'
REF = r'D:\AI\IndexTTS-2.5-test\ref\ref_m-5.wav'
PROMPT = "今天天气还不错，适合出门走走。我刚看完一部电影，感觉还行。"
OUT_DIR = r'D:\GPT-SoVITS\train-data\dafeiyu-low\wavs'
LOG = r'D:\AI\训练日志\s3_distill.log'
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # 0 = all

os.makedirs(OUT_DIR, exist_ok=True)

lines = [l.strip() for l in open(LIST, encoding='utf-8') if l.strip()]
if LIMIT:
    lines = lines[:LIMIT]
print(f"total lines: {len(lines)}", flush=True)

ok = fail = skip = 0
t0 = time.time()
with open(LOG, 'a', encoding='utf-8') as logf:
    for i, line in enumerate(lines, 1):
        try:
            wav_path, spk, lang, text = line.split('|')
        except ValueError:
            fail += 1; continue
        name = os.path.basename(wav_path).replace('.wav', '') + '_low.wav'
        out = os.path.join(OUT_DIR, name)
        if os.path.exists(out) and os.path.getsize(out) > 8000:
            skip += 1
            continue
        req = {
            "text": text, "text_lang": "zh",
            "ref_audio_path": REF, "prompt_text": PROMPT, "prompt_lang": "zh",
            "top_k": 20, "top_p": 0.6, "temperature": 0.6,
            "text_split_method": "cut5", "batch_size": 1,
            "speed_factor": 0.92, "ref_free": False, "streaming_mode": False,
        }
        data = json.dumps(req, ensure_ascii=False).encode('utf-8')
        rq = urllib.request.Request(API, data=data,
                                   headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            with urllib.request.urlopen(rq, timeout=120) as r:
                body = r.read()
            if len(body) > 8000:
                open(out, 'wb').write(body)
                ok += 1
            else:
                fail += 1
        except Exception as e:
            fail += 1
            logf.write(f"FAIL {name}: {e}\n")
        if i % 10 == 0:
            el = time.time() - t0
            print(f"[{i}/{len(lines)}] ok={ok} fail={fail} skip={skip} elapsed={el:.0f}s", flush=True)
print(f"DONE ok={ok} fail={fail} skip={skip}", flush=True)

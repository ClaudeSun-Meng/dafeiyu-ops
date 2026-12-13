---
name: tts-infer
description: "GPT-SoVITS 推理与语音后处理：把训练好的模型变成能听的语音，并做低音/哑嗓处理。用在这些情况：要合成试听、要把训练 ckpt 变成能推理的格式、要调参考音频/升调/语速、要给 qq_say 配低音链路、要测 F0 和高频占比。"
---

# GPT-SoVITS 推理与后处理

## 一、起推理服务（9881）

```bash
# 前提：tts_infer.yaml 的 custom 段已指向目标模型
cd /d/GPT-SoVITS/GPT-SoVITS-main
nohup "D:/GPT_SOVITS/venv/Scripts/python.exe" api_v2.py -a 127.0.0.1 -p 9881 \
  -c GPT_SoVITS/configs/tts_infer.yaml > /d/GPT-SoVITS/api-9881.log 2>&1 &
# 预热约 40s；GET /tts 返回 500 是正常的（缺参数），能返回 500 说明服务在
sleep 45; curl -sL -m 5 -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9881/tts
```

**端口被占**（TIME_WAIT / 僵尸）：换端口（9882/9883…），别硬杀。

## 二、合成（拿 JSON，别用 URL 拼长文本）

```python
import json, urllib.request
req = {
  "text": "...", "text_lang": "zh",
  "ref_audio_path": r"D:\AI\IndexTTS-2.5-test\ref\ref_m-5.wav",
  "prompt_text": "今天天气还不错，适合出门走走。我刚看完一部电影，感觉还行。",
  "prompt_lang": "zh",
  "top_k": 20, "top_p": 0.6, "temperature": 0.6,
  "text_split_method": "cut5", "batch_size": 1,
  "speed_factor": 0.92, "ref_free": False, "streaming_mode": False,
}
data = json.dumps(req, ensure_ascii=False).encode("utf-8")
rq = urllib.request.Request("http://127.0.0.1:9881/tts", data=data,
        headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
open(out, "wb").write(urllib.request.urlopen(rq, timeout=300).read())
```

**别用 `curl --data-binary @/tmp/x.json`**：MSYS 的 `/tmp` 路径在 Windows curl 下读不到，报 `error encountered when reading a file`。

## 三、训练 ckpt → 推理格式（必转）

训练产物是 `{model, iteration, optimizer, learning_rate}`，推理要 `{weight, config, info}`：

```python
import sys, torch
sys.path.insert(0, r'D:\GPT-SoVITS\GPT-SoVITS-main')
sys.path.insert(0, r'D:\GPT-SoVITS\GPT-SoVITS-main\GPT_SoVITS')
from GPT_SoVITS.utils import get_hparams_from_file
d = torch.load(ck_path, map_location='cpu', weights_only=False)
state = d['model'] if 'model' in d else d
hps = get_hparams_from_file(cfg_path)          # 训练目录里的 config.json
opt = {"weight": {k: v.half() for k, v in state.items() if "enc_q" not in k},
       "config": hps, "info": "xxx"}
torch.save(opt, out_path)
```

不转就报 `KeyError: 'config'`。

## 四、哑嗓后处理（标准链）

```python
FILTER = "highpass=f=70,lowpass=f=9000,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.98,loudnorm=I=-16:TP=-1.5:LRA=11"
# ffmpeg -y -i in.wav -af "<FILTER>" -ar 44100 tmp.wav
# ffmpeg -y -i tmp.wav -codec:a libmp3lame -qscale:a 4 out.mp3
```

- 现成脚本：`D:\MCBackup\scripts\_probe\warm-voice.py <in.wav> <out.mp3>`
- 实测效果：F0 246Hz、高频(>8k) 2.88%（原 3.49%）

## 五、评估口径

```python
# 中位 F0 + 高低频能量占比
y, sr = sf.read(path); frame, hop = int(sr*0.04), int(sr*0.01)
# 自相关估 F0；rfft 算 >8k 与 <200 占比
```

| 指标 | 合格线 |
|---|---|
| 中位 F0 | 220-260 Hz（目标） |
| 时长 | 文本长度 ×0.8-1.5，超过 2 倍=重复崩了 |
| 高频(>8k) | <3.0% 听着更"哑" |

## 六、硬坑

| 坑 | 症状 | 正解 |
|---|---|---|
| 参考音频太短 | `参考音频在3~10秒范围外` | 拼两段到 3-10s（ffmpeg concat） |
| 训练 ckpt 直接推理 | `KeyError: 'config'` | 先转 `{weight, config, info}` |
| v2Pro 的 s1 不是 s1v3 | `size of tensor a (512) vs (1024)` | v2Pro 需要配套 s1；s1v3 是 512，v2Pro 要 1024 |
| 端口被占 | `WinError 10048` | 换端口，别和 TIME_WAIT 硬碰 |
| curl 读不到 JSON | `error encountered when reading a file` | 用 Python urllib 发 |
| 服务未起 | `ECONNREFUSED` | 走 `start-voice.bat` 起 9881 |

## 七、按需启动（省 GPU/内存）

- 起：`D:\GPT-SoVITS\start-voice.bat`（占 GPU ~5G / 内存 ~3G）
- 停：`D:\GPT-SoVITS\stop-voice.bat`
- 未起时 `qq_say` 会**立即** ECONNREFUSED → 兜底 edge-tts（晓伊），不会卡超时

## 八、排障入口

- 错题本 grep：`参考音频`、`KeyError: 'config'`、`s1v3`、`voice.enabled`
- 运维档案 §十三 grep：`tts`、`音色`、`232Hz`
- 训练状态：`D:\AI\训练状态.md`

---
name: gpt-sovits-train
description: "GPT-SoVITS（v2/v2Pro）微调训练全流程：数据预处理、写训练配置、开训、评估挑 ckpt、常见崩溃修复。用在这些情况：要训新音色、要续训、训练崩了要查原因、要造低音语料、要换底模版本。"
---

# GPT-SoVITS 训练

## 一、环境铁律

| 项 | 要求 |
|---|---|
| Python | **3.10-3.11**（官方 `requires-python <3.12`，3.12 的 venv 白建） |
| torch | **阿里镜像的 CUDA wheel**（`mirrors.aliyun.com/pytorch-wheels/cu126/`），清华源给的是 **CPU 版** |
| 下载 | `-C -` 断点续传只有 ~150KB/s → **4 路 Range 并行**（每路 1MB/s） |
| GPU | 训练前**必须停推理 API**，否则 OOM |

## 二、数据预处理（三件套 + 环境变量）

```bash
export PYTHONPATH="D:/GPT_SOVITS/GPT-SoVITS-main;D:/GPT_SOVITS/GPT-SoVITS-main/GPT_SoVITS"
export inp_text=".../<exp>.list"      # path|speaker|ZH|text
export inp_wav_dir=".../wavs"
export exp_name="<exp>"
export i_part="0"; export all_parts="1"
export opt_dir="D:/GPT_SOVITS/train-data/<exp>"
export is_half="True"
export bert_pretrained_dir="D:/GPT_SOVITS/GPT-SoVITS-main/GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large"
export cnhubert_base_dir="D:/GPT_SOVITS/GPT-SoVITS-main/GPT_SoVITS/pretrained_models/chinese-hubert-base"
export pretrained_s2G=".../gsv-v2final-pretrained/s2G2333k.pth"
export s2config_path="D:/GPT_SOVITS/GPT-SoVITS-main/GPT_SoVITS/configs/s2.json"
export pretrained_sv=".../sv/pretrained_eres2netv2w24s4ep4.ckpt"   # 只有 v2Pro 需要

cd /d/GPT-SoVITS/GPT-SoVITS-main
python GPT_SoVITS/prepare_datasets/1-get-text.py
python GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py
python GPT_SoVITS/prepare_datasets/3-get-semantic.py
# v2Pro 额外：python GPT_SoVITS/prepare_datasets/2-get-sv.py
cp <opt_dir>/2-name2text-0.txt <opt_dir>/2-name2text.txt   # 训练读的是这个名
```

**缺任何一个环境变量 → `TypeError: path should be string... not NoneType`**。

## 三、训练配置（照抄改字段）

```json
{
  "train": {
    "log_interval": 50, "eval_interval": 200, "epochs": 40, "batch_size": 6,
    "save_every_epoch": 2, "if_save_latest": true, "if_save_every_weights": false,
    "gpu_numbers": "0",
    "pretrained_s2G": ".../s2G2333k.pth", "pretrained_s2D": ".../s2D2333k.pth"
  },
  "data": { "...": "沿用 s2.json", "exp_dir": "D:/GPT_SOVITS/train-data/<exp>" },
  "model": { "...": "沿用 s2.json", "version": "v2" },
  "s2_ckpt_dir": "D:/GPT_SOVITS/train-data/<exp>/logs_s2_v2"
}
```

**开训前必须存在**：`<exp_dir>/logs_s2_<version>/`（**源码硬编码写这里，不看 s2_ckpt_dir**）。

```bash
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PYTHONPATH="D:/GPT_SOVITS/GPT-SoVITS-main;D:/GPT_SOVITS/GPT-SoVITS-main/GPT_SoVITS"
cd /d/GPT-SoVITS/GPT-SoVITS-main
nohup "D:/GPT_SOVITS/venv/Scripts/python.exe" GPT_SoVITS/s2_train.py \
  -c GPT_SoVITS/configs/<cfg>.json > /d/AI/训练日志/<name>.log 2>&1 &
```

## 四、epoch 数量（经验值）

| 数据量 | 合适 epoch | 说明 |
|---|---|---|
| 230 段 × 3s | **20** | 50 会过拟合：句子重复拖长到 35s、F0 变平 |
| 226 段 × 3s（低音语料） | **40-80** | 40 到 305Hz，80 还是 305Hz（饱和） |

**判据**：合成 9s 左右的句子，如果输出 30s+ = 过拟合崩了，回退到更少 epoch。

## 五、硬坑

| 坑 | 症状 | 正解 |
|---|---|---|
| **保存路径硬编码** | `FileNotFoundError` at `save_checkpoint` | 源码第 551 行固定写 `{exp_dir}/logs_s2_{version}`，**手动 mkdir** |
| **自动 resume** | 想从头训却接着旧权重 | 源码扫 `logs_s2_*` 找最新 ckpt，**先移走旧 ckpt** |
| **`save_every_epoch` 缺失** | `AttributeError: 'HParams' object has no attribute 'save_every_epoch'` | 配置里补上 |
| **ckpt 名 `233333333333`** | 以为是 bug | 源码里写死的常量，不是 bug |
| **DataLoader 卡死** | epoch 5 之后单步 15 分钟 | `num_workers=4 + prefetch_factor=2` 在 Win 上偶发卡死 → 改 `num_workers=0` 并**删掉 `prefetch_factor`** |
| **训练 OOM** | `CUDA out of memory` | 训练前停推理 API；`batch_size` 降到 4-6 |
| **超长语料拖慢** | 某批次卡住 | 先扫音频时长，剔掉 >10s 的 |
| **v2Pro s1 不匹配** | `size of tensor a (512) vs (1024)` | s1v3 是 512，v2Pro 要 1024；要么找配套 s1，要么改走 v2 |
| **清华源 torch 是 CPU 版** | `torch.cuda.is_available() == False` | 从阿里 pytorch-wheels 下 CUDA wheel |
| **Python 3.12 不行** | 依赖装不上/运行崩 | 装 3.11（华为云镜像 4.6MB/s） |

## 六、评估与清理

每 10 epoch 采样一次：
1. 转推理格式 → 起 api → 合成固定文本
2. 测 中位 F0 / 时长 / 高频占比
3. 留最好的 2 个 ckpt，其余删（`logs_s2_v2/*.pth` 一个 500MB+）

```bash
# 只留推理格式（81MB）和最优训练 ckpt，清掉过拟合版
rm -rf <exp_dir>/logs_s2_v2/_archived_*
```

## 七、造低音语料（自蒸馏）

素材本身音高偏高、想压低时：
1. 用 ffmpeg/librosa 把参考音频降 3-7 半音（`librosa.effects.pitch_shift`）
2. 用降调参考 + 原文本 zero-shot 合成全部语料（`s3-distill.py`）
3. 用新语料重新预处理 + 训练
4. **代价**：降 5 半音后 F0 约 244-256Hz，但音色会略闷；降 7 会拖长

**参考实现**：`D:\MCBackup\scripts\_probe\s3-distill.py`

## 八、排障入口

- 错题本 grep：`R3`、`lightning`、`s2_train`、`checkpoint 目录`
- 运维档案 §十三 grep：`训练`、`epoch`、`过拟合`
- 训练状态：`D:\AI\训练状态.md`
- 训练日志：`D:\AI\训练日志\*.log`

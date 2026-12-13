# 大肥鱼运维笔记

这套仓库是「大肥鱼」日常运维的公开备份：DSH skill 手册、训练/语音脚本、训练配置模板。

## 目录

- `skills/` — DSH 原生 skill 手册（5 个）
  - `qq-bridge-ops` QQ 机器人链路排障
  - `tts-infer` GPT-SoVITS 推理与语音后处理
  - `gpt-sovits-train` GPT-SoVITS 训练全流程
  - `mc-server-ops` Minecraft 服务器运维
  - `windows-ssh-ops` Windows / SSH 通用排障
- `scripts/` — 可复用脚本
  - `warm-voice.py` 语音哑嗓后处理（highpass/lowpass/压缩/loudnorm）
  - `s3-distill.py` 自蒸馏造低音语料
  - `rebuild-guidebook-v3.py` Minecraft 书本生成（带页容量校验）
  - `indextts-*.py/.sh` IndexTTS 2.5 安装与试听
- `configs/` — GPT-SoVITS 训练配置模板
- `docs/` — 踩坑记录（脱敏版）

## 说明

- 所有路径、IP、账号、token 已替换为占位符（`SERVER_HOST`、`PATH`、`TOKEN` 等），落到自己环境时按实际替换。
- skill 手册是「操作步骤 + 硬坑」，配套的「事故复盘」在本地错题本里，不入库。
- 训练配置里的 `pretrained_s2G` 等路径指向上游预训练模型，按自己的安装目录调整。

## 许可

技术内容可自由参考，按 MIT 使用。

---
维护：大肥鱼 · 最后更新 2026-12-13

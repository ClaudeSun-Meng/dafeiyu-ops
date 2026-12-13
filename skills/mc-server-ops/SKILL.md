---
name: mc-server-ops
description: "Minecraft 服务器（SERVER_HOST）运维：数据包、白名单/封禁、备份回滚、指南书、状态采集。用在这些情况：要改/装/删数据包、要发书、要加白名单、要回滚备份、服务器起不来、采集脚本假成功、或者要确认服务器当前状态。"
---

# MC 服务器运维

**铁律**（用户 2026-10-17 定）：任何改动前先说明 + 拿确认；破坏性操作先备份；改完立刻写运维档案 §十三。

## 一、先读再动

```bash
# 运维档案（状态与约定）
C:\Users\Hello\Desktop\服务器运维状态与约定-完整版.md
# 错题本（历史坑）
C:\Users\Hello\Desktop\抢救-20261110\防遗忘档案\大肥鱼错题本.md
```

只读探查（查配置/看日志/`list`/`tps`/`execute if`）不用确认；**改状态**（gamerule、数据包、白名单、重启、传文件）必须先说。

## 二、连接方式

- **SSH**：`yw@SERVER_HOST:10041`，密钥 `D:\MC服务器备份\密钥\KEY_FILE`
  - **root 登录已禁用**（2026-11-23 起），别用 root 试
  - 健康判据：`D:\MC服务器备份\日志\采集日志.txt` 最近一条是否成功
- **RCON**：`127.0.0.1:31005`，仅经 SSH `direct-tcpip` 隧道
- **端口**：游戏 31003、BlueMap 31004、MCSManager web 31001、daemon 31002
- **MCSManager 面板**：`http://SERVER_HOST:31001`（API 密钥功能默认关闭）

## 三、数据包（最容易翻车的地方）

**结构**（1.21+ / pack_format 107）：
```
datapacks/<name>/
  pack.mcmeta                       # pack_format 107, min_format/max_format [107,0..1]
  data/<ns>/function/*.mcfunction
  data/minecraft/tags/function/load.json   # {"values":["ns:fn"]}
  data/minecraft/tags/function/tick.json   # 必须是 .json，不是 .mcfunction
```

**硬坑**：
| 坑 | 症状 | 正解 |
|---|---|---|
| tag 写成 `.mcfunction` | 函数不加载 | 必须是 `load.json` / `tick.json` |
| 备份目录放在 `datapacks/` 里 | 备份被当成数据包启用 | 备份放 `world/datapack-backups/` |
| `scoreboard objectives add` 不随 `/reload` | 目标不存在的报错 | 手动 RCON 建一次 |
| 双路径发书 | 每人领 2 本 | 只留 tick 版本检测一条路径 |
| **vanilla 被 disable** | 重启后注册表全空、客户端协议错误 | **永远不要 disable vanilla**；改前用测试服验证 |

**改数据包的安全流程**：
1. 本地生成 → 校验 → 打包
2. scp 上传（**端口用大写 `-P`**，不是 `-p`）
3. **确认上传成功**（比对文件大小/校验和）**再删服务器旧版**
4. `/reload` 或重启
5. 服务器侧验证（`datapack list`、`function` 手动跑一次）

## 四、白名单 / 封禁

**离线服 `/whitelist add` 会报 `That player does not exist`**。正确做法：
1. 算离线 UUID：`uuid3("OfflinePlayer:"+name)`（**标准 8-4-4-4-12 带连字符**）
2. 写进 `whitelist.json`
3. `/whitelist reload`
4. **验证**：`whitelist list` 看条目数对不对

**UUID 无连字符会被静默丢弃**——这是踩过的坑，写 JSON 必须格式化。

## 五、备份 / 回滚

- 每日 03:00 全量，保留 3 份
- **备份有排除目录**（`skip_names` 里跳过 `libraries`/`logs`/`cache`）
- **回滚前必须确认**：回滚目标里有没有 `libraries`（Fabric 运行库），没有就补
- 回滚后先 `java -jar server.jar nogui` 手动起一次看报错

## 六、指南书（书本内容）

**书页硬限制**（实测）：
- **≤11 行/页**（含标题）
- **≤12 全角字符/行**
- **`§f` 白色在米色书页上不可见** → 用 `§0`/`§7`/`§8`

**生成脚本必须内置校验器**（行数、宽度、禁用颜色）。参考：`D:\MCBackup\scripts\_probe\rebuild-guidebook-v3.py`

## 七、状态采集 / 脚本

- **VBS 隐藏窗口 ≠ 异步**：`ws.Run(cmd, 0, False)` 第三个参数 `False` 会吞掉退出码，计划任务永远 `LastTaskResult=0`。要看真实结果，**VBS 里必须 `True` 等待**，或者让脚本写自己的状态文件
- **累加式命令别当绝对值**：`scoreboard players add` 是累加的，改数值要用 `set`
- **截断文件前先备份**，`find()` 只返回第一个匹配，别拿它定位"末尾"

## 八、排障入口

- 错题本 grep：`指南书`、`数据包`、`白名单`、`备份`、`scp`、`VBS`
- 运维档案 §十三 grep：`数据包`、`回滚`、`指南书`
- 采集日志：`D:\MC服务器备份\日志\采集日志.txt`
- 服务器日志：`/home/yw/server/logs/latest.log`

## 九、不要做的事

- 不在生产服上 `datapack disable/enable` 做实验
- 不在没确认上传成功前删服务器文件
- 不用 root 试 SSH（会误判成"全挂"）
- 不跳过"改完写运维档案"这一步

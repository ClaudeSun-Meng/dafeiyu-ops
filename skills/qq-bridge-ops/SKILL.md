---
name: qq-bridge-ops
description: "QQ 机器人链路（SnowLuma + qq-bridge）的启动、重启、排障。用在这几类情况：QQ 不回消息、桥接改动不生效、重启后链路起不来、要改 MCP 工具或语音配置、要确认链路各段是否存活。"
---

# QQ 桥接链路运维

链路四段：**SnowLuma（QQ 网关）→ qq-bridge（桥接）→ DSH → MCP 子进程**。哪段断都能表现为"QQ 不回"。

## 一、快速体检（先跑这个，别猜）

```bash
# 1) SnowLuma：401=在，426=WS 在，000=没起
curl -sL -m 3 -o /dev/null -w "3000:%{http_code}\n" http://127.0.0.1:3000/
curl -sL -m 3 -o /dev/null -w "3001:%{http_code}\n" http://127.0.0.1:3001/
# 2) 桥接控制台
curl -sL -m 3 -o /dev/null -w "3100:%{http_code}\n" http://127.0.0.1:3100/
# 3) 锁文件（重启前必看）
cat "D:/QQ_BRIDGE/app/qq-bridge-0.2.2-rc1/state/bridge.lock"
# 4) 桥接日志尾（有没有「SnowLuma 已连接」）
tail -6 "D:/QQ_BRIDGE/app/qq-bridge-0.2.2-rc1/state/bridge.log"
```

判定：`3000=401` 且 `3001=426` 且 `3100=401` 且日志有「SnowLuma 已连接」= 全通。缺哪段补哪段。

## 二、冷启动顺序（重启后 / 全挂时）

1. **SnowLuma 先起**
   ```bash
   cd /d/SnowLuma && nohup "/d/node/node-v24.22.2-win-x64/node.exe" ./index.mjs > logs/manual.log 2>&1 &
   ```
2. **看 3000/3001 是否监听**
   ```bash
   powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 3000,3001 -State Listen | Select LocalPort,OwningProcess"
   ```
   **没监听 = QQ 账号没登录**，去 `http://127.0.0.1:5099` 在 WebUI 里点账号启动（账号 BOT_QQ）。这是**唯一必须人工的一步**。
3. **再起桥接**（SnowLuma 就绪后）
   ```bash
   cd /d/QQBridge/app/qq-bridge-0.2.2-rc1
   rm -f state/bridge.lock            # 旧锁会让它以为已有实例
   node src/bridge.js                 # 或 start-admin.bat（带循环重启）
   ```

## 三、硬坑（每条都真踩过）

| 坑 | 症状 | 正解 |
|---|---|---|
| **SnowLuma 只起 WebUI** | 3000/3001 无监听，日志停在 `WebUI listening` | 去 5099 点账号启动，**WebUI 监听 ≠ OneBot 就绪** |
| **重启后链路"起了一半"** | 桥接在跑但连不上 | 先补 SnowLuma 登录，桥接会自动重连 |
| **杀 SnowLuma 误伤主实例** | 杀完 3000/3001 立刻断 | 先看 `ParentProcessId` 判父子，**"没占端口"≠"不是主进程"**；主实例判据 = 它的子进程在监听 3000/3001 |
| **MCP 子进程不跟随重启** | 改了 `mcp-*.js` 行为不变 | 手动 `taskkill /F /PID <mcp 子进程>`，桥接会自动重开 |
| **桥接主进程权限高于当前会话** | `taskkill` 报 Access denied | 走 UAC：`Start-Process powershell -Verb RunAs`，杀完用 `start-admin.bat` 起 |
| **改 config 不生效** | 参数没变化 | 桥接读 config 是启动时加载，改完要重启桥接 |
| **发消息报"含敏感信息"** | 发送失败 | 消息里别带本机路径（`D:\...`）、`token=`、长 base64；说事不带路径 |
| **读 config.json 报 BOM 错** | `JSONDecodeError: Unexpected UTF-8 BOM` | 文件带 BOM，Python 用 `encoding="utf-8-sig"` 读 |
| **launcher.bat 起不来** | 隐藏窗口下静默失败 | 它依赖 `node` 在 PATH；直接用 node 全路径跑 `index.mjs` |

## 四、改配置的正确姿势

```bash
# config：D:\QQBridge\app\qq-bridge-0.2.2-rc1\config.json
# 关键段：socialV2.tts（语音）、socialV2.*（社交）、snowluma（网关地址）
# 改完 → 重启桥接 → 用 /api/status 或日志确认实际生效值
```

**语音链路速查**：`socialV2.tts.apiUrl` 指向 GPT-SoVITS 的 **9881**（按需启动，见 `tts-infer` 手册）；`enabled=false` 或不改时 `qq_say` 会走 edge-tts 兜底。`config.json` 带 BOM，Python 读要 `utf-8-sig`。

**改 MCP 工具代码**（`src/mcp-*.js`）：
1. 备份：`cp src/mcp-snowluma-safe.js src/mcp-snowluma-safe.js.bak-$(date +%H%M)`
2. 改完 **语法检查**：`node --check src/mcp-snowluma-safe.js`
3. **手动杀 MCP 子进程**（不杀不生效）
4. 测一次对应工具

## 五、排障入口

- 错题本：`C:\Users\Hello\Desktop\抢救-20261110\防遗忘档案\大肥鱼错题本.md`
  按关键词 grep：`SnowLuma`、`桥接`、`mcp`、`voice.enabled`
- 运维档案 §十三：`C:\Users\Hello\Desktop\服务器运维状态与约定-完整版.md`
- 桥接日志：`state/bridge.log`（当前）、`state/*.log`（历史）
- SnowLuma 日志：`D:\SnowLuma\logs\snowluma-YYYY-MM-DD.log`

## 六、不要做的事

- 不要 `taskkill` 名字里带 node 的全部进程（会连带杀掉 DSH 的 MCP）
- 不要在 SnowLuma 没就绪时反复重启桥接（会堆积僵尸）
- 不要用 `state/bridge.lock` 里的 PID 直接判断存活（可能是旧 PID）

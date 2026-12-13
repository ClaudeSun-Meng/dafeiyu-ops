---
name: windows-ssh-ops
description: "Windows 本机与 SSH 远程操作的通用排障：连接判断、文件截断/替换、PowerShell 与 MSYS 路径差异、权限与提权、进程辨识。用在这些情况：SSH 连不上或怀疑连不上、要改大文件的一部分、命令在 bash 里跑不通、要杀进程但 Access denied、要判断某个进程到底是什么。"
---

# Windows / SSH 通用操作

## 一、SSH 健康判断（别急着下结论）

**误判案例**（2026-12-07）：用 `root` 试连被拒 → 直接断言"三把私钥全挂"，实际 `yw` + p384 一直正常。

**正确判据顺序**：
1. **看采集日志最后一条**（`D:\MC服务器备份\日志\采集日志.txt`）——如果 5 分钟前成功过，就是通的
2. **用正确的用户**：`yw@SERVER_HOST:10041`（root 已禁）
3. **显式指定密钥**：`ssh -i "D:/MC_BACKUP/密钥/KEY_FILE" -p 10041 yw@host`
4. 看服务端 `last` / `auth.log` 有没有对应登录记录

**不要**：换三把密钥试一遍就宣布"全挂"；不要用 root 的失败当作证据。

## 二、文件编辑：先备份，后校验

**踩过的坑**（2026-11-10）：想截掉文件末尾 86 字节乱码，用 `b.find("明天凌晨再写。")` 定位，结果命中第一篇日记的结尾（3.2KB 处），92KB 文件被截成 3.2KB。

**规则**：
1. **破坏性操作前先 `cp` 备份**（带时间戳）
2. **`find()` / `indexOf()` 只返回第一个匹配**——定位"末尾"要用 `rfind()` 或从尾部扫描
3. **截断后立刻校验**：文件大小、行数、首尾内容
4. **大文件改动用"读全文 → 内存替换 → 整体写回"**，不要 `sed -i` 反复改

## 三、路径与命令的坑

| 场景 | 坑 | 正解 |
|---|---|---|
| **MSYS 的 `/tmp` 传给 Windows 程序** | `curl --data-binary @/tmp/x` 报 "error encountered when reading a file" | 用 Windows 路径（`D:\...`）或 Python `urllib` |
| **PowerShell `$pid`** | 是只读内置变量，赋值报错 | 改用 `$procId` |
| **PowerShell 读 JSON 带 BOM** | `Unexpected UTF-8 BOM` | `encoding="utf-8-sig"` |
| **bash 里写 Windows 路径** | 反斜杠被当转义 | 用 `/d/repo` 形式，或加引号 |
| **`taskkill` 杀不动** | `Access is denied`（进程权限更高） | 走 UAC：`Start-Process powershell -Verb RunAs` |
| **`scp` 端口参数** | 小写 `-p` 是保留属性，**大写 `-P` 才是端口** | `scp -P 10041 ...` |

## 四、进程辨识（别看错对象）

**踩过的坑**（2026-12-13）：杀一个"没占端口"的 `node ./index.mjs`，结果那是主实例，连带把服务打挂。

**判断顺序**：
1. **父链**：`Get-CimInstance Win32_Process -Filter "ProcessId=X" | Select ParentProcessId`
2. **端口归属**：`Get-NetTCPConnection -State Listen | Where OwningProcess -eq X`
3. **命令行**：有时读不到（权限），要换 `Get-CimInstance -Property CommandLine` 再试
4. **主实例判据**：**它的子进程在监听业务端口**——不是它自己有没有监听

**别按名字批量杀**（`taskkill /IM node.exe` 会连带干掉 DSH 的 MCP 子进程）。

## 五、提权

- 本会话默认**不是管理员**（`IsAdmin: False`）
- UAC 弹窗：`Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-Command','...'`
- **弹窗需要用户点"是"**；用户不在时别反复弹
- **Session 0 的系统进程**（服务/计划任务启的）用 UAC 也未必杀得动，可能要重启

## 六、排障入口

- 错题本 grep：`SSH`、`截断`、`find()`、`scp`、`Access denied`
- 通用规则：`C:\Users\Hello\.dsh\AGENTS.md`（操作铁律段）

## 七、不要做的事

- 不在没备份的情况下改大文件
- 不用 `find()` 定位"最后一个匹配"
- 不把 `Access denied` 当成"进程不存在"
- 不批量杀同名进程

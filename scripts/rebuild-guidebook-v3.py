#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""指南书 v3：按实测容量重排（每页 ≤11 行、每行 ≤12 全角单位、禁用 §f 白色）"""
import json
import shutil
from pathlib import Path

OUT = Path(r'D:\MCBackup\_probe\guidebook-new')
VER = 20261210
MAX_LINES = 11
MAX_WIDTH = 12.0

pages = [
    # 1
    "§6§l欢迎来到服务器！\n§8（2026.12 指南）\n\n§0本服特色：\n§8· 大箱子市场（交易）\n§8· 领地保护 / 连锁挖矿\n"
    "§8· 网页地图 / 假人挂机\n\n§8输入 §0/help §8查命令\n§8输入 §0/trigger guidebook\n§8重领本书",

    # 2 目录上
    "§6§l【目录 · 上】\n§8登录注册 …… §04\n§8圈地保护 …… §05\n§8查看领地 …… §06\n§8领地额度 …… §07\n"
    "§8分享撤销 …… §08\n§8子领地 …… §09\n§8传送家园 …… §010\n§8找朋友 …… §011\n§8公共传送 …… §012\n§8大箱子市场 …… §013",

    # 3 目录下
    "§6§l【目录 · 下】\n§8市场仓库 …… §014\n§8连锁挖矿 …… §015\n§8便捷潜影盒 …… §016\n§8TNT 红石 …… §017\n"
    "§8假人挂机 …… §018\n§8睡觉跳夜 …… §019\n§8死亡不掉落 …… §020\n§8网页地图 …… §021\n§8其他 …… §022",

    # 4 登录
    "§6§l【登录 / 注册】\n§0第一次进服：\n§0/register 密码 密码\n§0之后每次：\n§0/login 密码\n"
    "§8· 正版自动登录\n§8· 60 秒不登被踢\n§8· 密码忘了找管理\n§8· 别告诉别人",

    # 5 圈地
    "§6§l【圈地保护】\n§0金铲子右键地面：\n§8第一次点一个角\n§8走到对角再右键一次\n§0→ 这块地就是你的了\n"
    "§8改大小：站在领地\n§8对着角右键再走新位置\n§8取消：收起金铲子\n§8领地外别人能随便动\n§8重要东西先圈地",

    # 6 查看领地
    "§6§l【查看领地】\n§0木棍右键地面\n§8领地边界会显示：\n§e发光石 = 自己领地\n§6金块 = 别人领地\n"
    "§7白羊毛 = 子领地\n§6南瓜 = 管理员领地\n§0/claimlist\n§8看自己全部领地\n§0/trustlist\n§8看这块地给了谁",

    # 7 额度
    "§6§l【领地额度】\n§0每人最多 §04×4 区块\n§8（=64×64=4096 格）\n§8圈地是消耗制\n§8圈多大用多少\n"
    "§8放弃会退还\n§8额度一进服就满\n§8不会随时间增长\n§8放弃：\n§0/abandonclaim\n§8站在那块地里执行",

    # 8 分享
    "§6§l【分享 / 撤销】\n§0/trust 玩家名\n§8能建造、拆方块\n§0/containertrust\n§8能开箱子、用工作台\n"
    "§0/accesstrust 玩家名\n§8只能用床和按钮\n§0/untrust 玩家名\n§8撤销权限\n§8对谁公开：\n§0/trust public",

    # 9 子领地
    "§6§l【子领地】\n§0/subdivideclaims\n§8（简写 §0/sc§8）\n§8金铲子切子领地\n§8在自己领地两点角\n"
    "§0/basicclaims\n§8（简写 §0/bc§8）\n§8切回普通模式\n§8子领地显示白羊毛",

    # 10 传送家园
    "§6§l【传送与家园】\n§0/sethome 名称\n§8设置一个家\n§0/home 名称\n§8传送回家\n"
    "§0/homes\n§8列出所有家\n§0/delhome 名称\n§8删除家\n§8每人最多 §020 个家",

    # 11 找朋友
    "§6§l【找朋友玩】\n§0/tpa 玩家名\n§8请求传送过去\n§0/tpaccept §8接受\n§0/tpdecline §8拒绝\n"
    "§0/back §8回上一位置\n§0/rtp §8随机传远方\n§8（1000-2000 格）\n§0/spawn §8回出生点",

    # 12 传送点
    "§6§l【公共传送点】\n§0/warps\n§8查看所有传送点\n§0/warp 名称\n§8传送到那个点\n"
    "§8例子：§0/warp 商店\n§8管理员可设置：\n§0/setwarp · /delwarp",

    # 13 市场
    "§6§l【大箱子市场】\n§0右键市场村民\n§8打开 54 格面板\n§8（美西螈皮肤模型）\n§0购买：\n"
    "§8点面板里的物品\n§8背包要有买价\n§0上架：\n§8主手拿要卖的东西\n§8快捷栏放价格物品\n§8点「上架物品」",

    # 14 仓库
    "§6§l【市场 · 仓库】\n§8卖掉后钱去哪了？\n§0面板点「我的仓库」\n§8→ 箱子面板\n§8· 左键一条 = 领收益\n"
    "§8· Shift 左键 = 领同类\n§8· 底栏「一键领取」\n§8上架没放好会拒绝\n§8主手没物品\n§8快捷栏没价格物品",

    # 15 连锁
    "§6§l【连锁挖矿】\n§0手持工具+按住下蹲\n§8（Shift 键）\n§8对着矿脉/树干/树叶\n§0挖一下§8连锁整片\n"
    "§8· 镐子+下蹲 → 矿石\n§8· 斧头+下蹲 → 原木\n§8· 剪刀+下蹲 → 树叶\n§8· 站着只挖 1 格\n§8· 一次最多 §0100 格",

    # 16 潜影盒
    "§6§l【便捷潜影盒】\n§0不用放下也能开：\n§8· 手持潜影盒右键\n§8· 背包里右键潜影盒\n§8· 或按 §0K 键\n"
    "§8打开后直接拖物品\n§8进/出，不用再放下\n§8（模组功能）\n§8客户端不用装",

    # 17 TNT
    "§6§l【TNT 与红石】\n§0TNT 能正常爆炸\n§8并摧毁方块\n§8（领地保护除外）\n§0TNT 复制机可用：\n"
    "§8活塞推已点燃的 TNT\n§8注意：大量 TNT 卡服\n§8请节制使用",

    # 18 假人
    "§6§l【假人与挂机】\n§8假人是假玩家\n§8让远处机器继续运转\n§0/player 名字 spawn\n§8生成一个假人\n"
    "§0/player 名字 kill\n§8删除假人\n§8所有玩家都能用\n§8假人会占玩家名额",

    # 19 睡觉
    "§6§l【睡觉跳夜】\n§0只要 1 个人睡觉\n§8全服就跳过夜晚\n§8不用等所有人一起睡\n§8雨天也能睡\n§8但不会清掉雷雨",

    # 20 死亡不掉落
    "§6§l【死亡不掉落】\n§0死亡不掉落§8物品\n§8和经验\n§8可以放心探索\n§8打怪、挖矿\n§8重生后回出生点\n§8或 §0/sethome§8 的家",

    # 21 地图
    "§6§l【网页地图】\n§8浏览器打开：\n§0SERVER_HOST:31004\n§8看全服地形\n§8玩家实时位置\n§8手机电脑都能看\n§8不用装东西",

    # 22 其他
    "§6§l【其他】\n§8· 每天 §003:00§8 备份\n§8  保留最近 3 份\n§8· 全书 §02026-12-10\n§8· §0/trigger guidebook\n"
    "§8  重领最新版\n§8· 遇事不决先打 §0/help\n§8· 有问题找管理员\n§0祝玩得开心！",
]

WIDTH_LIMIT = MAX_WIDTH


def line_width(line: str) -> float:
    w = 0.0
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '§' and i + 1 < len(line):
            i += 2
            continue
        w += 1.0 if ord(ch) > 0x2E7F else 0.5
        i += 1
    return w


problems = []
for pi, page in enumerate(pages, 1):
    lines = page.split('\n')
    if len(lines) > MAX_LINES:
        problems.append((pi, 0, len(lines), f'行数 {len(lines)} > {MAX_LINES}'))
    if '§f' in page:
        problems.append((pi, 0, 0, '含 §f 白色（书页不可见）'))
    for li, line in enumerate(lines, 1):
        wd = line_width(line)
        if wd > WIDTH_LIMIT:
            problems.append((pi, li, wd, line))

if problems:
    print('[!] 校验失败：')
    for p in problems:
        print('  ', p)
    raise SystemExit(1)
print(f'[OK] {len(pages)} 页：行数≤{MAX_LINES}、宽度≤{WIDTH_LIMIT}、无 §f')

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / 'data' / 'guidebook' / 'function').mkdir(parents=True)
(OUT / 'data' / 'minecraft' / 'tags' / 'function').mkdir(parents=True)

pages_snbt = json.dumps(pages, ensure_ascii=False)
(OUT / 'data' / 'guidebook' / 'function' / 'give_book.mcfunction').write_text(
    'give @s minecraft:written_book[minecraft:written_book_content='
    '{title:"服务器指南·2026.12",author:"服务器",pages:' + pages_snbt + '}]\n', encoding='utf-8')

(OUT / 'data' / 'guidebook' / 'function' / 'ensure_objective.mcfunction').write_text(
    'scoreboard objectives add guidebook_trigger trigger\n'
    'scoreboard objectives add guidebook_ver dummy\n', encoding='utf-8')
(OUT / 'data' / 'guidebook' / 'function' / 'tick.mcfunction').write_text(
    'execute as @a[scores={guidebook_trigger=1..}] run function guidebook:claim_manual\n'
    f'execute as @a unless score @s guidebook_ver matches {VER} run function guidebook:claim_book\n', encoding='utf-8')
(OUT / 'data' / 'guidebook' / 'function' / 'claim_book.mcfunction').write_text(
    f'scoreboard players set @s guidebook_ver {VER}\n'
    'function guidebook:give_book\n'
    'tellraw @s {"text":"[服务器] 已发放最新版指南书（2026.12），输入 /trigger guidebook 可重领","color":"yellow"}\n', encoding='utf-8')
(OUT / 'data' / 'guidebook' / 'function' / 'claim_manual.mcfunction').write_text(
    'scoreboard players set @s guidebook_trigger 0\n'
    f'scoreboard players set @s guidebook_ver {VER}\n'
    'function guidebook:give_book\n'
    'tellraw @s {"text":"[服务器] 已重领最新版指南书（2026.12）","color":"yellow"}\n', encoding='utf-8')
(OUT / 'data' / 'minecraft' / 'tags' / 'function' / 'load.json').write_text(
    json.dumps({"values": ["guidebook:ensure_objective"]}, ensure_ascii=False), encoding='utf-8')
(OUT / 'data' / 'minecraft' / 'tags' / 'function' / 'tick.json').write_text(
    json.dumps({"values": ["guidebook:tick"]}, ensure_ascii=False), encoding='utf-8')
(OUT / 'pack.mcmeta').write_text(json.dumps({
    "pack": {"description": "服务器指南书 2026.12 v3（容量重排）",
             "pack_format": 107, "min_format": [107, 0], "max_format": [107, 1]}
}, ensure_ascii=False, indent=2), encoding='utf-8')
print('[OK] 数据包已生成，版本', VER)

# -*- coding: utf-8 -*-
"""第 10 轮：补译扫描器漏掉的短 UI 单词。

背景：早期扫描器把「单个英文单词」误判为标识符而跳过，
导致 Close / Workshops / Convert / Recycler 等按钮文本漏译。

本脚本按 (文件, 行号, 原文) 精确替换，不靠正则猜。
每一条都经过人工核对上下文，确认是玩家可见文本。

**绝对不改**（已在下方 EXCLUDE 注释中说明）：
    - WorkshopManager.cs:128/135  "Workshops"  ← 存档节点名
    - DeployableModel.cs:330/333/338 "Deploying"/"Deployed" ← 存档字段名
    - "None" / "bottom" / "part" / "persistent" ← 标识符
    - "ASSEMBLY" / "CONSTRUCTION" ← 阶段常量名
    - "<b>{0}</b>" 等 ← 格式串
"""
import argparse
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'src', 'GC')
ZH = os.path.join(ROOT, 'analysis', 'zh_manual.json')
KEYS = os.path.join(ROOT, 'analysis', 'keys_auto.json')

# (文件, 行号, 原文, 键, 中文, 英文原文)
# 行号仅用于定位确认，实际替换按「该行内该字面量」进行
FIXES = [
    ('GroundConstructionScenario.cs', 243, 'Close',
     '#LOC_GC_GroundConstructionScenario_Close', '关闭', 'Close'),
    ('GroundConstructionScenario.cs', 263, 'Workshops',
     '#LOC_GC_GroundConstructionScenario_WorkshopsWindowTitle', '车间', 'Workshops'),
    ('OneTimeResourceConverter.cs', 131, 'Convert',
     '#LOC_GC_OneTimeResourceConverter_Convert', '转换', 'Convert'),
    ('OneTimeResourceConverter.cs', 153, 'Close',
     '#LOC_GC_OneTimeResourceConverter_Close', '关闭', 'Close'),
    ('Containers/DeployableKitContainer.cs', 143, 'Deploy',
     '#LOC_GC_DeployableKitContainer_Deploy', '展开', 'Deploy'),
    # 注意：DeployableKitContainer.cs:143/441 的 "Deploy"/"Launch" 是
    # update_unfocusedRange() 的参数，用作 Events[ename] 的索引键，**不能翻译**。
    # 事件本身的 guiName 已由 KSPEvent 特性的 #LOC 键处理。
    ('Containers/DeployableKitContainer.cs', 446, 'Container',
     '#LOC_GC_DeployableKitContainer_ContainerName', '容器', 'Container'),
    # 注意：DeployableKitContainerConstrains.cs:9-12 的 Bulkhead/Length/Width/Height
    # 是 `public const string`，被 switch case 和存档字段使用，**不能翻译**。
    # 它们的显示名已由第 30/37/44/51 行的 KSPField guiName 处理。
    ('WorkshopModel/AssemblyWorkshop.cs', 311, 'Open',
     '#LOC_GC_AssemblyWorkshop_Open', '打开', 'Open'),
    ('WorkshopModel/ConstructionWorkshop.cs', 515, 'Recycler',
     '#LOC_GC_ConstructionWorkshop_Recycler', '回收站', 'Recycler'),
    ('WorkshopModel/VesselKitWorkshop.cs', 339, 'Close',
     '#LOC_GC_VesselKitWorkshop_Close', '关闭', 'Close'),
    ('WorkshopModel/WorkshopBase.cs', 243, 'Idle',
     '#LOC_GC_WorkshopBase_StateIdle', '空闲', 'Idle'),
    ('WorkshopModel/WorkshopBase.cs', 247, 'Deployed',
     '#LOC_GC_WorkshopBase_StateDeployed', '已展开', 'Deployed'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    zh = json.load(io.open(ZH, encoding='utf-8'))
    keys = json.load(io.open(KEYS, encoding='utf-8'))

    byfile = {}
    for rel, line, text, key, zh_text, en in FIXES:
        byfile.setdefault(rel, []).append((line, text, key, zh_text, en))

    done = 0
    for rel, items in sorted(byfile.items()):
        p = os.path.join(SRC, rel.replace('/', os.sep))
        if not os.path.exists(p):
            print(f'  [跳过] {rel} 不存在')
            continue
        lines = io.open(p, encoding='utf-8-sig', errors='ignore').read().split('\n')
        n = 0
        for line_no, text, key, zh_text, en in sorted(items, key=lambda z: -z[0]):
            idx = line_no - 1
            if idx < 0 or idx >= len(lines):
                print(f'  [!!] {rel}:{line_no} 越界')
                continue
            line = lines[idx]
            needle = f'"{text}"'
            if needle not in line:
                print(f'  [!!] {rel}:{line_no} 未找到 {needle}')
                continue
            if f'GCLoc.Loc("{key}")' in line:
                continue
            # 替换为该行内第一次出现的字面量
            newline = line.replace(needle, f'GCLoc.Loc("{key}")', 1)
            if newline != line:
                lines[idx] = newline
                n += 1
                done += 1
            zh[key] = zh_text
            keys[key] = en
        if n and not dry:
            io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
        if n:
            print(f'  {"[预览]" if dry else "[已改]"} {rel}  ({n} 处)')

    if not dry:
        io.open(ZH, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(zh, ensure_ascii=False, indent=1, sort_keys=True))
        io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'\n共 {"将" if dry else "已"}处理 {done} 处，词典 {len(zh)} 条')
    return 0


if __name__ == '__main__':
    sys.exit(main())

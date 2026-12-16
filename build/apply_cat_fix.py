# -*- coding: utf-8 -*-
"""执行 GCLoc.Cat 占位符修复。

对每处 Cat 调用：
    1. 把原键值按 {N} 拆成 前缀/后缀
    2. 前缀写回原键（去掉 {N}）
    3. 后缀若非空，新建 <原键>_Suffix 键
    4. 代码改为 Cat(原键, 值, 后缀键)
"""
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

# (文件, 行号, 原键, 原代码片段, 新代码片段, 后缀值 or None)
FIXES = [
    ('Containers/ModuleConstructionKit.cs',
     'GCLoc.Cat("#LOC_GC_ModuleConstructionKit_DeployingKitIn", kit.Name, "\\n")',
     'GCLoc.Cat("#LOC_GC_ModuleConstructionKit_DeployingKitIn", kit.Name, '
     '"#LOC_GC_ModuleConstructionKit_DeployingKitIn_Suffix", "\\n")',
     '#LOC_GC_ModuleConstructionKit_DeployingKitIn', '正在展开 ', ' 套件，剩余'),

    ('Containers/ModuleConstructionKit.cs',
     'GCLoc.Cat("#LOC_GC_ModuleConstructionKit_FixingKitIn", kit.Name, "\\n")',
     'GCLoc.Cat("#LOC_GC_ModuleConstructionKit_FixingKitIn", kit.Name, '
     '"#LOC_GC_ModuleConstructionKit_FixingKitIn_Suffix", "\\n")',
     '#LOC_GC_ModuleConstructionKit_FixingKitIn', '正在固定 ', ' 套件，剩余'),

    ('UI/RecyclerWindow.cs',
     'GCLoc.Cat("#LOC_GC_RecyclerWindow_Requires", Utils.formatBigValue((float)ec, " EC"))',
     'GCLoc.Cat("#LOC_GC_RecyclerWindow_Requires", Utils.formatBigValue((float)ec, " EC"))',
     '#LOC_GC_RecyclerWindow_Requires', '需要：', None),

    ('WorkshopModel/ConstructionWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_TransferResources", target_kit.Kit.Name)',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_TransferResources", target_kit.Kit.Name, '
     '"#LOC_GC_ConstructionWorkshop_TransferResources_Suffix")',
     '#LOC_GC_ConstructionWorkshop_TransferResources', '向 ', ' 转移资源'),

    ('WorkshopModel/ConstructionWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_SkippedCrewInside", p.partInfo.title)',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_SkippedCrewInside", p.partInfo.title, '
     '"#LOC_GC_ConstructionWorkshop_SkippedCrewInside_Suffix")',
     '#LOC_GC_ConstructionWorkshop_SkippedCrewInside', '已跳过「', '」：内部有船员'),

    ('WorkshopModel/ConstructionWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_NoSpaceLeft", req.resource.def.name)',
     'GCLoc.Cat("#LOC_GC_ConstructionWorkshop_NoSpaceLeft", req.resource.def.name, '
     '"#LOC_GC_ConstructionWorkshop_NoSpaceLeft_Suffix")',
     '#LOC_GC_ConstructionWorkshop_NoSpaceLeft', '「', '」已无剩余空间。'),

    ('WorkshopModel/ProtoWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_ProtoWorkshop_TimeLeft", Utils.formatTimeDelta(EndUT - now))',
     'GCLoc.Cat("#LOC_GC_ProtoWorkshop_TimeLeft", Utils.formatTimeDelta(EndUT - now))',
     '#LOC_GC_ProtoWorkshop_TimeLeft', '剩余时间：', None),

    ('WorkshopModel/VesselKitWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_VesselKitWorkshop_TimeLeft", Utils.formatTimeDelta(ETA))',
     'GCLoc.Cat("#LOC_GC_VesselKitWorkshop_TimeLeft", Utils.formatTimeDelta(ETA))',
     '#LOC_GC_VesselKitWorkshop_TimeLeft', '剩余时间：', None),

    ('Workshops/GroundWorkshop.cs',
     'GCLoc.Cat("#LOC_GC_GroundWorkshop_Efficiency", Efficiency.ToString("P"),',
     'GCLoc.Cat("#LOC_GC_GroundWorkshop_Efficiency", Efficiency.ToString("P"),',
     '#LOC_GC_GroundWorkshop_Efficiency', '效率：', None),
]


def main():
    zh = json.load(io.open(ZH, encoding='utf-8'))
    keys = json.load(io.open(KEYS, encoding='utf-8'))
    done = 0

    # 按文件分组处理
    byfile = {}
    for item in FIXES:
        byfile.setdefault(item[0], []).append(item)

    for rel, items in byfile.items():
        p = os.path.join(SRC, rel.replace('/', os.sep))
        t = io.open(p, encoding='utf-8-sig', errors='ignore').read()
        for _, old, new, k, pre, post in items:
            # 1) 更新键值：前缀
            zh[k] = pre
            keys[k] = pre if not re.search(r'[\u4e00-\u9fff]', keys.get(k, '')) else keys[k]
            # 2) 后缀键
            if post is not None:
                ks = k + '_Suffix'
                zh[ks] = post
                keys[ks] = post
            # 3) 改代码
            if old != new:
                if old in t:
                    t = t.replace(old, new)
                    done += 1
                else:
                    print(f'  [!!] 未匹配 {rel}: {old[:70]}')
            else:
                done += 1        # 仅改键值，不改代码
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)

    io.open(ZH, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(zh, ensure_ascii=False, indent=1, sort_keys=True))
    io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'\n完成 {done} 处，词典 {len(zh)} 条')
    return 0


if __name__ == '__main__':
    sys.exit(main())

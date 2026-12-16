# -*- coding: utf-8 -*-
"""把部件 cfg 的 title/description 改为 #LOC 键，并生成对应词典条目。

用法：
    python localize_parts.py --dry-run
    python localize_parts.py --apply

要点（规范第 2 号坑）：
    - name / 模块名 / 资源名 等内部标识符**绝对不能**改，只改 title / description。
    - manufacturer 也改（玩家可见）。
    - 键名 #LOC_GC_Part_<name>_Title / _Desc / _Manuf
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
SRC_GD = os.path.join(ROOT, 'src', 'GC', 'GameData', 'GroundConstruction')
PARTS = os.path.join(SRC_GD, 'Parts')
ZH = os.path.join(ROOT, 'analysis', 'zh_manual.json')

# 部件中文名（沿用上游语义，重新措辞）
PART_ZH = {
    'DIYKit': ('地面套件容器',
               'DIY 套件是一包工具、图纸与高科技部件，用于在异地建造飞行器——前提是你已经备好足够的原料、一座车间和电源。'),
    'OrbitalKitContainer2': ('可对接套件容器',
                             'DIY 套件是一包工具、图纸与高科技部件，用于在异地建造飞行器——前提是你已经备好足够的原料、一座车间和电源。此容器专为轨道建造设计，自带对接端口以便外部访问。'),
    'OrbitalKitContainer': ('可对接套件容器（旧版）',
                            'DIY 套件是一包工具、图纸与高科技部件，用于在异地建造飞行器——前提是你已经备好足够的原料、一座车间和电源。此容器专为轨道建造设计，自带对接端口以便外部访问。'),
    'MagneticFork': ('磁力叉车',
                     '借助 AI 控制的磁场，精确搬运任意物体。'),
    'SpaceCrane': ('太空吊车',
                   '这台装置整合了性能不错的探测核心、反作用轮、RCS 推进器、电池、燃料电池、燃料箱，以及四个可安装发动机的挂点。简单说，它是一体式飞船，专门用于把货箱从一个天体运到另一个天体。'),
    'GroundAssemblyLine': ('地面组装线',
                           '小巧但极为先进的工厂，几乎能从无到有地生产 DIY 套件——当然，前提是你有足够的资源、电力和合格的工程师随行。自带组装空间。'),
    'InlineGroundWorkshop': ('直列车间',
                             '这个铁罐子的空间与设备刚够建造附近的 DIY 套件，尽管慢得让人难受。'),
    'MobileWorkshop': ('移动车间',
                       '这台重型载具空间充裕、装备齐全，只要手边有合适的 DIY 套件，什么都能造。'),
    'OrbitalAssemblyLine': ('轨道组装线',
                            '这座先进工厂专为零重力环境设计，能快速生产组装新 DIY 套件所需的一切，但需要一个组装空间来容纳容器。'),
    'OrbitalAssemblySpace': ('轨道组装空间',
                             '这个带屏蔽的隔舱是 DIY 套件组装期间存放容器的理想场所。它还配有磁力阻尼器，可固定容器，避免昂贵设备被撞坏、也避免坎巴拉人被打飞的杂物伤到。'),
    'OrbitalWorkshop': ('轨道车间',
                        '功能完备的零重力车间，可容纳 6 名工程师，并配备顶级的轨道建造设备。'),
}

MANUF_ZH = 'AT 工业'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    zh = json.load(io.open(ZH, encoding='utf-8'))
    added = 0

    for dp, dn, fn in os.walk(PARTS):
        for f in sorted(fn):
            if not f.endswith('.cfg'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC_GD).replace('\\', '/')
            text = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            orig = text

            m = re.search(r'^\s*name\s*=\s*(\S+)', text, re.M)
            if not m:
                continue
            name = m.group(1)
            if name not in PART_ZH:
                print(f'  [跳过] {rel}: 未知部件 {name}')
                continue
            title_zh, desc_zh = PART_ZH[name]

            k_title = f'#LOC_GC_Part_{name}_Title'
            k_desc = f'#LOC_GC_Part_{name}_Desc'
            k_manuf = f'#LOC_GC_Part_{name}_Manuf'

            # 替换 title
            new, n1 = re.subn(r'^(\s*title\s*=\s*).*$', rf'\g<1>{k_title}',
                              text, count=1, flags=re.M)
            if n1:
                text = new
            # 替换 manufacturer
            new, n2 = re.subn(r'^(\s*manufacturer\s*=\s*).*$', rf'\g<1>{k_manuf}',
                              text, count=1, flags=re.M)
            if n2:
                text = new
            # 替换 description（可能跨行，用非贪婪到行尾）
            new, n3 = re.subn(r'^(\s*description\s*=\s*)[^\n]*$', rf'\g<1>{k_desc}',
                              text, count=1, flags=re.M)
            if n3:
                text = new

            zh[k_title] = title_zh
            zh[k_desc] = desc_zh
            if n2:
                zh[k_manuf] = MANUF_ZH
            added += n1 + n2 + n3

            if text != orig and not dry:
                io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
            print(f'  {"[预览]" if dry else "[已改]"} {rel}  '
                  f'(title={n1} manuf={n2} desc={n3})')

    if not dry:
        io.open(ZH, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(zh, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'\n共处理 {added} 个字段，词典现有 {len(zh)} 条')
    return 0


if __name__ == '__main__':
    sys.exit(main())

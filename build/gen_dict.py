# -*- coding: utf-8 -*-
"""生成 zh-cn.cfg 词典骨架（从 keys_auto.json）。

输出 KSP Localization 格式：
    #LOC_GC_Xxx = 中文

未翻译的键先填英文原文占位，后续替换。
"""
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
KEYS = os.path.join(ROOT, 'analysis', 'keys_auto.json')
ZH = os.path.join(ROOT, 'analysis', 'zh_manual.json')
OUT = os.path.join(ROOT, 'src', 'GC', 'GameData', 'GroundConstruction',
                   'Localization', 'zh-cn.cfg')

HEADER = '''// GroundConstruction 简体中文词典
// 上游：allista/GroundConstruction v2.7.1
// 本文件由 GroundConstruction-CN 项目维护
//
// 说明：
//   1. 所有界面文本通过 #LOC_GC_* 键查表，DLL 内不含中文。
//   2. 改游戏语言即可切回英文，无需重装。
//   3. 含 {0} 的条目按 C# string.Format 语义替换，占位符顺序必须与原英文一致。
//   4. 含 <color> / <b> / <size> 的富文本标签原样保留。
//
// 格式参照 KSP 官方 Localization 规范与 000_USITools/Localization/zh-cn.cfg。

Localization
{
\tzh-cn
\t{
'''


def main():
    keys = json.load(io.open(KEYS, encoding='utf-8'))
    manual = {}
    if os.path.exists(ZH):
        manual = json.load(io.open(ZH, encoding='utf-8'))

    lines = [HEADER]
    cur_module = None
    done = 0
    for k in sorted(keys):
        parts = k.split('_')
        # 键格式 #LOC_GC_<模块>_<用途>，split 后下标 2 是模块
        module = parts[2] if len(parts) > 2 else 'Misc'
        if module != cur_module:
            cur_module = module
            lines.append(f'\t// ---- {module} ----\n')
        v = manual.get(k)
        if v is None:
            v = keys[k]          # 未翻译：先用英文
        else:
            done += 1
        lines.append(f'\t{k} = {v}\n')
    lines.append('\t}\n}\n')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(''.join(lines))
    print(f'已写出 {OUT}')
    print(f'  总键数: {len(keys)}')
    print(f'  已译:   {done}')
    print(f'  待译:   {len(keys) - done}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

# -*- coding: utf-8 -*-
"""全盘扫描：哪些部件挂了 GroundConstruction 的车间模块。

GC 通过 FindModuleImplementing<ConstructionWorkshop>() 和
FindModuleImplementing<AssemblyWorkshop>() 找车间。
这两个是基类，所有继承它们的实现类都算：

    ConstructionWorkshop  <- GroundWorkshop
                          <- SingleVesselConstructionWorkshop
    AssemblyWorkshop      <- GroundAssemblyWorkshop
                          <- SinglePartAssemblyWorkshop
                          <- SingleVesselAssemblyWorkshop

本脚本扫描 GameData 下所有 .cfg（含 MM 补丁），
提取 PART 名与它挂的车间模块，输出完整清单。
"""
import io
import os
import re
import sys
from collections import OrderedDict

sys.stdout.reconfigure(encoding='utf-8')

# 可通过环境变量 KSP_DIR 覆盖（指向 KSP 安装目录）
KSP_DIR = os.environ.get('KSP_DIR', r'E:\Kerbal Space Program')
GAMEDATA = os.path.join(KSP_DIR, 'GameData')

CONSTRUCTION = {
    'ConstructionWorkshop',
    'GroundWorkshop',
    'SingleVesselConstructionWorkshop',
}
ASSEMBLY = {
    'AssemblyWorkshop',
    'GroundAssemblyWorkshop',
    'SinglePartAssemblyWorkshop',
    'SingleVesselAssemblyWorkshop',
}
ALL = CONSTRUCTION | ASSEMBLY


def strip_comments(text):
    """去掉 // 注释（不处理字符串内的 //，这些 cfg 里没有）。"""
    out = []
    for line in text.split('\n'):
        # 去掉行内注释
        idx = line.find('//')
        if idx >= 0:
            # 简单判断：// 前若引号数为偶数，则是注释
            if line[:idx].count('"') % 2 == 0:
                line = line[:idx]
        out.append(line)
    return '\n'.join(out)


def find_blocks(text, pattern):
    """找到所有 `pattern` 声明，再取其后的 { } 块，返回 (起始位置, 块内容)。

    部件声明的 `{` 通常在下一行，所以不能要求同一行内出现。
    """
    results = []
    for m in re.finditer(r'^[ \t]*' + pattern, text, re.M):
        # 从声明处向后找第一个 {
        brace = text.find('{', m.end())
        if brace < 0:
            continue
        # 声明与 { 之间不能有别的部件声明（避免跨块）
        between = text[m.end():brace]
        if '@PART[' in between or 'PART[' in between:
            continue
        depth = 0
        i = brace
        while i < len(text):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    results.append((m.start(), text[m.start():i + 1]))
                    break
            i += 1
    return results


def parse_part_name(block):
    """从 PART 块里提取 name = xxx（顶层，非模块内）。"""
    m = re.search(r'^\s{0,8}name\s*=\s*(\S+)', block, re.M)
    return m.group(1) if m else None


def main():
    rows = []
    for root, dirs, files in os.walk(GAMEDATA):
        # 跳过 Squad 原版（不含 GC 车间）
        if 'Squad' in root.split(os.sep):
            continue
        for f in files:
            if not f.endswith('.cfg'):
                continue
            p = os.path.join(root, f)
            try:
                raw = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            except OSError:
                continue
            text = strip_comments(raw)
            if not any(m in text for m in ALL):
                continue
            rel = os.path.relpath(p, GAMEDATA).replace('\\', '/')

            # 两种格式：@PART[Name] （MM 补丁）和 PART { name = X }（原始定义）
            for pos, block in find_blocks(text, r"@?PART\[[^\]]*\]"):
                m = re.match(r'\s*@?PART\[([^\]]+)\]', block)
                pname = m.group(1) if m else None
                if not pname:
                    continue
                # 提取该块内挂的车间模块
                mods = []
                for mm in re.finditer(r'name\s*=\s*(\w+)', block):
                    mod = mm.group(1)
                    if mod in ALL:
                        after = block[mm.end():mm.end() + 300]
                        wt = re.search(r'workshopType\s*=\s*(\w+)', after)
                        eff = re.search(r'Efficiency\s*=\s*([\d.]+)', after)
                        mods.append((mod, wt.group(1) if wt else '?',
                                     eff.group(1) if eff else '?'))
                if mods:
                    rows.append((pname, rel, mods))

            for pos, block in find_blocks(text, r"@?PART\s"):
                if '[' in block[:40]:
                    continue        # 已由上面处理
                pname = parse_part_name(block)
                if not pname:
                    continue
                mods = []
                for mm in re.finditer(r'name\s*=\s*(\w+)', block):
                    mod = mm.group(1)
                    if mod in ALL:
                        after = block[mm.end():mm.end() + 300]
                        wt = re.search(r'workshopType\s*=\s*(\w+)', after)
                        eff = re.search(r'Efficiency\s*=\s*([\d.]+)', after)
                        mods.append((mod, wt.group(1) if wt else '?',
                                     eff.group(1) if eff else '?'))
                if mods:
                    rows.append((pname, rel, mods))

    # 输出
    print(f'找到 {len(rows)} 处车间模块挂载\n')
    print('=' * 90)
    for pname, rel, mods in sorted(rows):
        print(f'\n部件: {pname}')
        print(f'  文件: {rel}')
        for mod, wt, eff in mods:
            kind = '建造' if mod in CONSTRUCTION else '组装'
            print(f'  - {mod:<34} {kind}  type={wt:<8} eff={eff}')
    print('\n' + '=' * 90)

    # 按部件汇总
    print('\n按部件汇总（去重）：')
    agg = OrderedDict()
    for pname, rel, mods in rows:
        agg.setdefault(pname, []).extend(mods)
    for pname, mods in sorted(agg.items()):
        kinds = []
        for mod, wt, eff in mods:
            kinds.append(f'{wt}({eff})' if eff != '?' else wt)
        print(f'  {pname:<28} {", ".join(kinds)}')
    print(f'\n合计 {len(agg)} 个部件')


if __name__ == '__main__':
    sys.exit(main())

# -*- coding: utf-8 -*-
"""GroundConstruction 汉化改造：硬编码字面量 -> #LOC 键。

用法：
    python localize.py --scan            只扫描，输出待改清单
    python localize.py --apply           执行改造
    python localize.py --report out.md   输出报告

键名规则（沿用 MKS 项目约定）：
    #LOC_GC_<模块>_<用途>
    例：#LOC_GC_AssemblySpace_NotAssembled
"""
import argparse
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'GC')

# 字符串字面量：@"..." | "..."
LIT = re.compile(r'@"((?:[^"]|"")*)"|"((?:[^"\\]|\\.)*)"')

# 不翻译的：路径、标识符、格式串、SaveGame 后缀、层名、资源名
SKIP_PATTERNS = [
    r'^GroundConstruction/',
    # 纯标识符：必须含下划线/点号，或内部有大写字母（驼峰）。
    # 单个普通英文单词（Close/Convert/Recycler）是 UI 文本，不能排除。
    r'^(?=.*[_\.])[A-Za-z_][A-Za-z0-9_.]*$',
    r'^[A-Z][a-z]+[A-Z][A-Za-z0-9]*$',
    r'^-before_',                       # SaveGame 后缀
    r'^0\.0 ',                          # guiFormat
    r'^local \{\}',
    r'^\{\}, VesselID',                 # 调试输出
    r'^MeshMetric',
    r'^Wid - ', r'^Hgt - ',             # 约束类型常量
    r'^Local Scenery$',
    r'^\{GetInstanceID\(\)\}',
    r'^GC-category$',                   # 图标资源名
    r'^\{\}\{\}\{\}$',
    r'^#LOC_',                          # 已改造的键名，不是待译文本
    r'^\s*$',
]

# 判定为玩家可见的上下文关键词
UI_CTX = re.compile(
    r'GUILayout\.|GUIContent|\.guiName\s*=|\.text\s*=|ScreenMessages|Utils\.Message'
    r'|GUILayout\.Button|GUILayout\.Window'
    r'|Utils\.ButtonSwitch|Utils\.LeftRightChooser|tooltip|warning|status\s*='
    r'|Title\s*=|Display\s*=|Name\s*=>|\.Draw\(|AppendLine|AppendFormat'
    r'|PostScreenMessage|\.Tag\('
    # 特性参数里的 guiName 是最常见的 UI 文本来源
    r'|KSPField\s*\([^)]*guiName|KSPEvent\s*\([^)]*guiName'
    r'|guiFormat'
    # 属性/字段的显示串
    r'|_Display\s*=>|_Display\s*=|Info\s*=>'
    # 状态与提示
    r'|Stalled|DeploymentInfo|ETA\s*='
)

# 判定为日志的上下文
LOG_CTX = re.compile(r'Debug\.|\.Log\(|\.Warning\(|\.Error\(|Exception|throw new')


def is_skip(text):
    for p in SKIP_PATTERNS:
        if re.search(p, text):
            return True
    return False


def classify(line):
    if LOG_CTX.search(line):
        return 'log'
    if UI_CTX.search(line):
        return 'ui'
    return 'unknown'


def unescape(s):
    """把 C# 字面量内容还原成实际字符串（保留占位符）。"""
    return s.replace('\\"', '"').replace('\\n', '\n').replace('\\\\', '\\')


def module_of(path):
    """从文件路径推出模块名。"""
    rel = os.path.relpath(path, SRC).replace('\\', '/')
    base = os.path.splitext(os.path.basename(rel))[0]
    return base


def scan():
    items = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'bin' in dp or 'Assets' in dp:
            continue
        for f in sorted(fn):
            if not f.endswith('.cs'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            if rel.startswith('Properties/') or 'AssemblyInfo' in rel:
                continue
            lines = io.open(p, encoding='utf-8-sig', errors='ignore').read().split('\n')
            for i, line in enumerate(lines, 1):
                for m in LIT.finditer(line):
                    raw = m.group(1) if m.group(1) is not None else m.group(2)
                    if len(raw) <= 3:
                        continue
                    if is_skip(raw):
                        continue
                    items.append({
                        'file': rel, 'line': i,
                        'text': unescape(raw), 'raw': raw,
                        'ctx': line.strip()[:120],
                        'kind': classify(line),
                        'module': module_of(p),
                    })
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scan', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--json')
    args = ap.parse_args()

    items = scan()
    ui = [x for x in items if x['kind'] == 'ui']
    unk = [x for x in items if x['kind'] == 'unknown']
    log = [x for x in items if x['kind'] == 'log']

    print(f'扫描 {SRC}')
    print(f'  总计 {len(items)} 条')
    print(f'  UI 玩家可见: {len(ui)}')
    print(f'  待定:        {len(unk)}')
    print(f'  日志:        {len(log)}')

    if args.json:
        io.open(args.json, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(items, ensure_ascii=False, indent=1))
        print(f'\n已写出 {args.json}')

    if args.report:
        with io.open(args.report, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# 待改造清单\n\n')
            for kind, label in [('ui', '玩家可见'), ('unknown', '待定'), ('log', '日志')]:
                sel = [x for x in items if x['kind'] == kind]
                f.write(f'## {label}（{len(sel)} 条）\n\n')
                cur = None
                for x in sel:
                    if x['file'] != cur:
                        cur = x['file']
                        f.write(f'\n### {cur}\n\n| 行 | 原文 |\n|---|---|\n')
                    f.write(f'| {x["line"]} | `{x["text"][:100]}` |\n')
                f.write('\n')
        print(f'已写出 {args.report}')

    return 0


if __name__ == '__main__':
    sys.exit(main())

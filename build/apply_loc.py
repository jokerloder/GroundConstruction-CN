# -*- coding: utf-8 -*-
"""GroundConstruction 汉化改造：把硬编码 UI 字面量替换为 #LOC 键。

用法：
    python apply_loc.py --dry-run     预览
    python apply_loc.py --apply       执行

改造策略（按代码模式，安全优先）：
    A. Utils.Message("TEXT")            -> Utils.Message(GCLoc.Loc("#LOC_..."))
    B. guiName = "TEXT"                 -> guiName = "#LOC_..."       (KSP 自动解析)
    C. Title = "TEXT"                   -> Title = GCLoc.Loc("#LOC_...")
    D. 其他已识别为 UI 的字面量         -> 手动清单，不自动改

只自动改 A、B、C 三类可确定安全的模式；其余输出到 manual.md 供人工处理。
"""
import argparse
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', 'src', 'GC'))

# 模式 A：Utils.Message("...")
PAT_MSG = re.compile(r'Utils\.Message\(\s*"((?:[^"\\]|\\.)*)"\s*\)')
# 模式 B：guiName = "..."  (KSPField/KSPEvent 特性内，KSP 会自动解析 #LOC)
PAT_GUINAME = re.compile(r'(guiName\s*=\s*)"((?:[^"\\]|\\.)*)"')
# 模式 C：Title = "..."
PAT_TITLE = re.compile(r'(\bTitle\s*=\s*)"((?:[^"\\]|\\.)*)"')


def slug(text, maxlen=42):
    """把英文文本转成键名片段。"""
    s = text.strip()
    s = re.sub(r'<[^>]+>', '', s)              # 去富文本
    s = re.sub(r'\{[^}]*\}', '', s)            # 去占位符
    s = re.sub(r'[^A-Za-z0-9]+', ' ', s)
    words = [w for w in s.split() if w]
    # 逐词累加，超长时停在词边界，避免出现 "CannotBeL" 这种半截词
    out = ''
    for w in words:
        piece = w[0].upper() + w[1:]
        if out and len(out) + len(piece) > maxlen:
            break
        out += piece
    return out if out else 'Text'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    keys = {}       # key -> english
    manual = []     # (file, line, text, ctx)
    changed = 0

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
            module = os.path.splitext(f)[0]
            text = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            orig = text
            file_changes = 0

            # A. Utils.Message
            def repl_msg(m):
                nonlocal file_changes
                en = m.group(1)
                if not en.strip():
                    return m.group(0)
                k = f'#LOC_GC_{module}_{slug(en)}'
                keys.setdefault(k, en)
                file_changes += 1
                return f'Utils.Message(GCLoc.Loc("{k}"))'
            text = PAT_MSG.sub(repl_msg, text)

            # B. guiName = "..." （特性内，KSP 自动解析键，直接写键名）
            def repl_gui(m):
                nonlocal file_changes
                en = m.group(2)
                if not en.strip():
                    return m.group(0)
                k = f'#LOC_GC_{module}_{slug(en)}'
                keys.setdefault(k, en)
                file_changes += 1
                return f'{m.group(1)}"{k}"'
            text = PAT_GUINAME.sub(repl_gui, text)

            # C. Title = "..."
            def repl_title(m):
                nonlocal file_changes
                en = m.group(2)
                if not en.strip():
                    return m.group(0)
                k = f'#LOC_GC_{module}_{slug(en)}'
                keys.setdefault(k, en)
                file_changes += 1
                return f'{m.group(1)}GCLoc.Loc("{k}")'
            text = PAT_TITLE.sub(repl_title, text)

            if text != orig:
                changed += file_changes
                if not dry:
                    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
                print(f'  {"[预览]" if dry else "[已改]"} {rel}  ({file_changes} 处)')

    print(f'\n共 {"将" if dry else "已"}改造 {changed} 处，涉及 {len(keys)} 个唯一键')

    # 输出键表
    out = os.path.join(HERE, '..', 'analysis', 'keys_auto.json')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'键表已写出: {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

# -*- coding: utf-8 -*-
"""第 2 轮改造：处理 GUIContent / GUILayout / 状态文本等复杂模式。

用法：
    python apply_loc2.py --dry-run
    python apply_loc2.py --apply

覆盖模式：
    A. new GUIContent("TEXT", ...)        -> new GUIContent(GCLoc.Loc("#LOC_..."), ...)
    B. new GUIContent(x, "TOOLTIP")       -> new GUIContent(x, GCLoc.Loc("#LOC_..."))
    C. GUILayout.Label("TEXT", ...)       -> GUILayout.Label(GCLoc.Loc("#LOC_..."), ...)
    D. Utils.LeftRightChooser(x,y,"TEXT") -> ...GCLoc.Loc("#LOC_...")
    E. Colors.*.Tag("TEXT")               -> Colors.*.Tag(GCLoc.Loc("#LOC_..."))
    F. Utils.ButtonSwitch("TEXT", ...)    -> ...GCLoc.Loc("#LOC_...")

不处理的（输出到 manual 清单）：
    - 含 $ 插值或 {} 占位符的（需按段拼接，人工判断）
    - 多行字符串拼接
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
AUTO_KEYS = os.path.join(HERE, '..', 'analysis', 'keys_auto.json')

# 含占位符或插值的：不自动改
RISKY = re.compile(r'\{[^}]*\}|^@?"')

# 不是待译文本的：单位串、空串、单字符、纯符号、纯 ASCII 单位
NOT_TEXT = re.compile(
    r'^\s*$'                       # 空串
    r'|^[\s]?[a-zA-Z]{1,2}$'       # 单位如 " u" " EC" "u" "t"
    r'|^[^\w\s]{1,3}$'             # 纯符号如 "^" "X" "◉" "▶▶" "⇶"
    r'|^[0-9.]+$'                  # 纯数字
)


def slug(text, maxlen=42):
    s = re.sub(r'<[^>]+>', '', text)
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'[^A-Za-z0-9]+', ' ', s)
    words = [w for w in s.split() if w]
    out = ''
    for w in words:
        piece = w[0].upper() + w[1:]
        if out and len(out) + len(piece) > maxlen:
            break
        out += piece
    return out if out else 'Text'


def load_keys():
    if os.path.exists(AUTO_KEYS):
        return json.load(io.open(AUTO_KEYS, encoding='utf-8'))
    return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    keys = load_keys()
    # 已有键反查：英文 -> 键，避免重复键
    rev = {}
    for k, v in keys.items():
        rev.setdefault(v, k)

    total = 0
    manual = []

    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'bin' in dp or 'Assets' in dp:
            continue
        for f in sorted(fn):
            if not f.endswith('.cs'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            if rel.startswith('Properties/') or 'AssemblyInfo' in rel or f == 'GCLoc.cs':
                continue
            module = os.path.splitext(f)[0]
            text = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            orig = text
            n = 0

            def key_for(en):
                """复用已有键，否则新建。"""
                if en in rev:
                    return rev[en]
                k = f'#LOC_GC_{module}_{slug(en)}'
                # 冲突时加后缀
                base = k
                i = 2
                while k in keys and keys[k] != en:
                    k = f'{base}_{i}'
                    i += 1
                keys[k] = en
                rev[en] = k
                return k

            def make_repl(pattern, build, label):
                """通用替换器：pattern 捕获英文，build 生成替换文本。"""
                nonlocal text, n
                def _r(m):
                    nonlocal n
                    en = m.group('en')
                    if not en.strip():
                        return m.group(0)
                    if NOT_TEXT.search(en):
                        return m.group(0)          # 单位/符号，不译
                    if RISKY.search(en) and '{}' in en:
                        manual.append((rel, label, en, m.group(0)[:100]))
                        return m.group(0)
                    if en.startswith('#LOC_'):
                        return m.group(0)
                    k = key_for(en)
                    n += 1
                    return build(m, k)
                text = re.sub(pattern, _r, text)

            # A. new GUIContent("TEXT", ...) —— 第一个参数是显示文本
            make_repl(
                r'new GUIContent\(\s*"(?P<en>(?:[^"\\]|\\.)*)"',
                lambda m, k: f'new GUIContent(GCLoc.Loc("{k}")',
                'GUIContent-主文本')

            # B. GUIContent(x, "TOOLTIP") —— 第二个参数是 tooltip
            make_repl(
                r'(?<=,\s)"(?P<en>(?:[^"\\]|\\.)*)"(?=\s*\))',
                lambda m, k: f'GCLoc.Loc("{k}")',
                'tooltip')

            # C. GUILayout.Label("TEXT", ...)
            make_repl(
                r'GUILayout\.Label\(\s*"(?P<en>(?:[^"\\]|\\.)*)"',
                lambda m, k: f'GUILayout.Label(GCLoc.Loc("{k}")',
                'GUILayout.Label')

            # D. Utils.LeftRightChooser(x, y, "TEXT")
            make_repl(
                r'(Utils\.LeftRightChooser\([^,]+,[^,]+,\s*)"(?P<en>(?:[^"\\]|\\.)*)"',
                lambda m, k: f'{m.group(1)}GCLoc.Loc("{k}")',
                'LeftRightChooser')

            # E. Colors.X.Tag("TEXT")
            make_repl(
                r'(Colors\.\w+\.Tag\(\s*)"(?P<en>(?:[^"\\]|\\.)*)"',
                lambda m, k: f'{m.group(1)}GCLoc.Loc("{k}")',
                'Colors.Tag')

            # F. Utils.ButtonSwitch("TEXT", ...)
            make_repl(
                r'(Utils\.ButtonSwitch\(\s*)"(?P<en>(?:[^"\\]|\\.)*)"',
                lambda m, k: f'{m.group(1)}GCLoc.Loc("{k}")',
                'ButtonSwitch')

            if text != orig:
                total += n
                if not dry:
                    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
                print(f'  {"[预览]" if dry else "[已改]"} {rel}  ({n} 处)')

    print(f'\n共 {"将" if dry else "已"}改造 {total} 处，键总数 {len(keys)}')
    io.open(AUTO_KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'键表: {AUTO_KEYS}')

    if manual:
        print(f'\n需人工处理 {len(manual)} 处：')
        for rel, label, en, ctx in manual[:20]:
            print(f'  {rel} [{label}] {en[:60]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

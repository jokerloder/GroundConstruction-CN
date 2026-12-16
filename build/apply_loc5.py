# -*- coding: utf-8 -*-
"""第 5 轮：处理与已改造主文本同行的 tooltip / 第二参数。

问题来源：第 2 轮给 GUIContent 的第一个参数加了 GCLoc.Loc 后，
第 4 轮「该行已含 GCLoc.Loc 则跳过」的保护把同行的 tooltip 也跳过了。

本脚本专治这种：找 GUIContent(GCLoc.Loc(...), "TOOLTIP") 里的第二参数。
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
KEYS = os.path.join(ROOT, 'analysis', 'keys_auto.json')

# GUIContent( 已改造的第一参数 , "TOOLTIP"
PAT = re.compile(
    r'(new GUIContent\(\s*(?:GCLoc\.Loc\("[^"]*"\)|Colors\.\w+\.Tag\([^)]*\))\s*,\s*)'
    r'"(?P<en>(?:[^"\\]|\\.)*)"'
)

NOT_TEXT = re.compile(
    r'^\s*$|^[\s]?[a-zA-Z]{1,2}$|^[^\w\s]{1,4}$|^[0-9.]+$|^#LOC_|\{[^}]*\}'
)


def slug(text, maxlen=42):
    s = re.sub(r'<[^>]+>', '', text)
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'[^A-Za-z0-9]+', ' ', s)
    out = ''
    for w in [x for x in s.split() if x]:
        p = w[0].upper() + w[1:]
        if out and len(out) + len(p) > maxlen:
            break
        out += p
    return out or 'Text'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    keys = json.load(io.open(KEYS, encoding='utf-8')) if os.path.exists(KEYS) else {}
    rev = {}
    for k, v in keys.items():
        rev.setdefault(v, k)

    total = 0
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'bin' in dp or 'Assets' in dp:
            continue
        for f in sorted(fn):
            if not f.endswith('.cs') or f == 'GCLoc.cs':
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            module = os.path.splitext(f)[0]
            text = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            orig = text
            n = 0

            def _r(m):
                nonlocal n
                en = m.group('en')
                if NOT_TEXT.search(en):
                    return m.group(0)
                if en in rev:
                    k = rev[en]
                else:
                    k = f'#LOC_GC_{module}_{slug(en)}'
                    base, i = k, 2
                    while k in keys and keys[k] != en:
                        k = f'{base}_{i}'; i += 1
                    keys[k] = en
                    rev[en] = k
                n += 1
                return f'{m.group(1)}GCLoc.Loc("{k}")'

            text = PAT.sub(_r, text)
            if text != orig:
                total += n
                if not dry:
                    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
                print(f'  {"[预览]" if dry else "[已改]"} {rel}  ({n} 处)')

    print(f'\n共 {"将" if dry else "已"}改造 {total} 处，键总数 {len(keys)}')
    io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())

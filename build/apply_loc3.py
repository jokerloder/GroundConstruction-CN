# -*- coding: utf-8 -*-
"""第 3 轮改造：多行字符串拼接、单行无占位符文本。

用法：
    python apply_loc3.py --dry-run
    python apply_loc3.py --apply

处理模式：
    A. 连续 "..." + "..." 多行拼接  -> GCLoc.Cat("#LOC_A", "#LOC_B")
       理由：中文语序与英文不同，必须整句翻译，不能拆成片段
    B. 单行无占位符 "TEXT"          -> GCLoc.Loc("#LOC_...")

排除：
    - 含 {占位符} 或 $ 插值的（第 4 轮人工处理）
    - 单位串、符号、路径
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
KEYS = os.path.join(HERE, '..', 'analysis', 'keys_auto.json')

NOT_TEXT = re.compile(
    r'^\s*$'
    r'|^[\s]?[a-zA-Z]{1,2}$'
    r'|^[^\w\s]{1,3}$'
    r'|^[0-9.]+$'
    r'|^#LOC_'
    r'|^GroundConstruction/'
    r'|^-before_'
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

    total_a = total_b = 0

    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'bin' in dp or 'Assets' in dp:
            continue
        for f in sorted(fn):
            if not f.endswith('.cs') or f == 'GCLoc.cs':
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            if rel.startswith('Properties/') or 'AssemblyInfo' in rel:
                continue
            module = os.path.splitext(f)[0]
            text = io.open(p, encoding='utf-8-sig', errors='ignore').read()
            orig = text

            def key_for(en):
                if en in rev:
                    return rev[en]
                k = f'#LOC_GC_{module}_{slug(en)}'
                base, i = k, 2
                while k in keys and keys[k] != en:
                    k = f'{base}_{i}'; i += 1
                keys[k] = en
                rev[en] = k
                return k

            # ---- A. 多行拼接："a " +\n "b" ----
            # 匹配 2 段以上的纯字面量拼接（中间可换行、可有缩进）
            PAT_MULTI = re.compile(
                r'"(?P<first>(?:[^"\\]|\\.)*)"'
                r'(?:\s*\+\s*\n\s*)"(?P<second>(?:[^"\\]|\\.)*)"'
                r'((?:\s*\+\s*\n\s*"[^"]*")*)'
            )

            def repl_multi(m):
                nonlocal total_a
                parts = [m.group('first'), m.group('second')]
                rest = m.group(3)
                if rest:
                    parts += re.findall(r'"([^"]*)"', rest)
                joined = ''.join(parts)
                # 含占位符或已经是键的跳过
                if re.search(r'\{[^}]*\}', joined) or joined.startswith('#LOC_'):
                    return m.group(0)
                if NOT_TEXT.search(joined):
                    return m.group(0)
                k = key_for(joined)
                total_a += 1
                return f'GCLoc.Loc("{k}")'

            text = PAT_MULTI.sub(repl_multi, text)

            if text != orig:
                if not dry:
                    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
                print(f'  {"[预览]" if dry else "[已改]"} {rel}  (拼接 {total_a} 处累计)')

    print(f'\n拼接合并: {total_a} 处')
    io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    print(f'键总数: {len(keys)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

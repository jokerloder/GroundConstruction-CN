# -*- coding: utf-8 -*-
"""第 4 轮改造：按行号精确替换剩余的单行无占位符文本。

用法：
    python apply_loc4.py --list              列出候选
    python apply_loc4.py --dry-run           预览
    python apply_loc4.py --apply             执行

与前三轮不同：本脚本不靠正则猜模式，而是按 localize.py 的扫描结果，
逐条按 (文件, 行号, 原文) 精确替换。这样不会误伤。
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
SCAN = os.path.join(ROOT, 'analysis', 'remaining.json')
KEYS = os.path.join(ROOT, 'analysis', 'keys_auto.json')

# 纯符号 / 单位 / 已改造 / 非 UI
EXCLUDE = re.compile(
    r'^\s*$'
    r'|^[\s]?[a-zA-Z]{1,2}$'
    r'|^[^\w\s]{1,4}$'
    r'|^[0-9.]+$'
    r'|^#LOC_'
    r'|^GroundConstruction/'
    r'|^-before_'
    r'|\{[^}]*\}'          # 含占位符
    r'|\$"'                # 含插值
)

# 这些文件/行不是玩家可见文本
SKIP_FILE = ('GCLoc.cs',)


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


def candidates():
    if not os.path.exists(SCAN):
        return []
    items = json.load(io.open(SCAN, encoding='utf-8'))
    out = []
    for x in items:
        if x['kind'] not in ('ui', 'unknown'):
            continue
        if x['file'] in SKIP_FILE:
            continue
        t = x['text']
        if EXCLUDE.search(t):
            continue
        out.append(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    dry = not args.apply

    cands = candidates()
    if args.list or dry:
        print(f'候选 {len(cands)} 条：')
        for x in cands:
            print(f'  {x["file"]}:{x["line"]}  {x["text"][:64]!r}')
        if args.list:
            return 0

    keys = json.load(io.open(KEYS, encoding='utf-8')) if os.path.exists(KEYS) else {}
    rev = {}
    for k, v in keys.items():
        rev.setdefault(v, k)

    # 按文件分组，按行号倒序处理（避免行号偏移）
    byfile = {}
    for x in cands:
        byfile.setdefault(x['file'], []).append(x)

    done = 0
    for rel, items in sorted(byfile.items()):
        p = os.path.join(SRC, rel.replace('/', os.sep))
        if not os.path.exists(p):
            print(f'  [跳过] {rel} 不存在')
            continue
        lines = io.open(p, encoding='utf-8-sig', errors='ignore').read().split('\n')
        module = os.path.splitext(os.path.basename(rel))[0]
        n = 0
        for x in sorted(items, key=lambda z: -z['line']):
            idx = x['line'] - 1
            if idx < 0 or idx >= len(lines):
                continue
            line = lines[idx]
            en = x['text']
            # 该行已经含 GCLoc.Loc（插值里嵌套改造过的），整行跳过，避免破坏
            if 'GCLoc.Loc' in line:
                continue
            # 该行必须确实含这个字面量（转义后）
            esc = en.replace('\\', '\\\\').replace('"', '\\"')
            needle1 = f'"{esc}"'
            needle2 = f'"{en}"'
            if needle1 not in line and needle2 not in line:
                continue
            # 生成键
            if en in rev:
                k = rev[en]
            else:
                k = f'#LOC_GC_{module}_{slug(en)}'
                base, i = k, 2
                while k in keys and keys[k] != en:
                    k = f'{base}_{i}'; i += 1
                keys[k] = en
                rev[en] = k
            # 判断该行是否已在 GCLoc.Loc(...) 里（避免重复包裹）
            if f'GCLoc.Loc("{k}")' in line:
                continue
            newline = line.replace(needle1, f'GCLoc.Loc("{k}")', 1) if needle1 in line \
                else line.replace(needle2, f'GCLoc.Loc("{k}")', 1)
            if newline != line:
                lines[idx] = newline
                n += 1
                done += 1
        if n and not dry:
            io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
        if n:
            print(f'  {"[预览]" if dry else "[已改]"} {rel}  ({n} 处)')

    print(f'\n共 {"将" if dry else "已"}改造 {done} 处，键总数 {len(keys)}')
    io.open(KEYS, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(keys, ensure_ascii=False, indent=1, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())

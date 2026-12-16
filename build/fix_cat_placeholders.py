# -*- coding: utf-8 -*-
"""修复 GCLoc.Cat 路径下的占位符问题。

问题：GCLoc.Cat 只做字符串拼接，不解析 {0}。
      如果键值含 {0}，拼接后会显示字面 "{0}"。

修法：把「前缀{0}后缀」拆成「前缀」+「后缀」两个键，
      代码改为 Cat(前缀键, 值, 后缀键)。

本脚本自动扫描 Cat 调用点，输出需改的代码与键。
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


def main():
    zh = json.load(io.open(ZH, encoding='utf-8'))
    keys = json.load(io.open(KEYS, encoding='utf-8'))

    report = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'Assets' in dp:
            continue
        for f in sorted(fn):
            if not f.endswith('.cs'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p, encoding='utf-8-sig', errors='ignore'), 1):
                for m in re.finditer(r'GCLoc\.Cat\(\s*"(#LOC_GC_[A-Za-z0-9_]+)"', line):
                    k = m.group(1)
                    v = zh.get(k, '')
                    if re.search(r'\{\d+\}', v):
                        report.append((rel, i, k, v, line.strip()))

    if not report:
        print('✓ 无问题')
        return 0

    print(f'需修复 {len(report)} 处：\n')
    for rel, i, k, v, code in report:
        print(f'{rel}:{i}')
        print(f'  键: {k}')
        print(f'  值: {v!r}')
        print(f'  码: {code[:100]}')
        print()

    # 生成拆分方案
    print('=' * 60)
    print('拆分方案：')
    for rel, i, k, v, code in report:
        # 按 {N} 切分
        parts = re.split(r'\{\d+\}', v)
        if len(parts) == 2:
            pre, post = parts
            print(f'\n{k}')
            print(f'  前缀: {pre!r}')
            print(f'  后缀: {post!r}')
        elif len(parts) > 2:
            print(f'\n{k}  ← 多个占位符，需手工处理')
            print(f'  值: {v!r}')

    return 0


if __name__ == '__main__':
    sys.exit(main())

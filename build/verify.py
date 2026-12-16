# -*- coding: utf-8 -*-
"""GroundConstruction 汉化校验：编译前必过。

检查项：
    1. 源码引用的每个 #LOC 键，词典里都有
    2. 词典里的每个键，源码或 cfg 里确实用到（无死键）
    3. 词典条目的 {N} 占位符数量与原英文一致
    4. 富文本标签成对（<b>/</b>、<color>/</color>、<i>/</i>、<size>/</size>）
    5. 部件 cfg 的 title/description/manufacturer 都是 #LOC 键
    6. DLL 内不含中文（需先编译）
    7. 词典里不使用 <<1>> 这类 KSP 特殊占位符

退出码：0 全部通过 / 1 有问题 / 2 参数错误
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
GD = os.path.join(SRC, 'GameData', 'GroundConstruction')
DICT = os.path.join(GD, 'Localization', 'zh-cn.cfg')
KEYS = os.path.join(ROOT, 'analysis', 'keys_auto.json')

TAG_PAIRS = [('b', '</b>'), ('i', '</i>'), ('color', '</color>'),
             ('size', '</size>'), ('u', '</u>')]


def parse_dict(path):
    """解析 Localization cfg，返回 {键: 值}。"""
    out = {}
    if not os.path.exists(path):
        return out
    for line in io.open(path, encoding='utf-8-sig', errors='ignore'):
        s = line.strip()
        if not s or s.startswith('//') or s in ('Localization', '{', '}'):
            continue
        if '=' not in s:
            continue
        k, _, v = s.partition('=')
        k, v = k.strip(), v.strip()
        if k.startswith('#'):
            out[k] = v
    return out


def src_keys():
    """收集源码引用的键，返回 {键: [位置]}。"""
    out = {}
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'bin' in dp or 'Assets' in dp:
            continue
        for f in fn:
            if not f.endswith('.cs'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p, encoding='utf-8-sig', errors='ignore'), 1):
                for k in re.findall(r'#LOC_GC_[A-Za-z0-9_]+', line):
                    out.setdefault(k, []).append(f'{rel}:{i}')
    return out


def cfg_keys():
    """收集 cfg 里引用的键。"""
    out = {}
    for dp, dn, fn in os.walk(GD):
        for f in fn:
            if not f.endswith('.cfg'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, GD).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p, encoding='utf-8-sig', errors='ignore'), 1):
                for k in re.findall(r'#LOC_GC_[A-Za-z0-9_]+', line):
                    out.setdefault(k, []).append(f'{rel}:{i}')
    return out


def placeholders(s):
    return re.findall(r'\{(\d+)(?::[^}]*)?\}', s)


def main():
    fails = []
    warns = []

    d = parse_dict(DICT)
    sk = src_keys()
    ck = cfg_keys()
    used = set(sk) | set(ck)
    keys = json.load(io.open(KEYS, encoding='utf-8')) if os.path.exists(KEYS) else {}

    print(f'词典条目:   {len(d)}')
    print(f'源码引用键: {len(sk)}')
    print(f'cfg 引用键: {len(ck)}')
    print(f'合计引用:   {len(used)}')
    print()

    # 1. 引用了但词典没有
    miss = sorted(used - set(d))
    if miss:
        fails.append(f'[1] {len(miss)} 个键被引用但词典缺失')
        for k in miss[:20]:
            loc = (sk.get(k) or ck.get(k))[:2]
            fails.append(f'      {k}  @ {loc}')

    # 2. 词典有但没人用
    dead = sorted(set(d) - used)
    if dead:
        warns.append(f'[2] {len(dead)} 个死键（词典有、无人引用）')
        for k in dead[:20]:
            warns.append(f'      {k}')

    # 3. 占位符一致性
    bad_ph = []
    for k, v in d.items():
        if k not in keys:
            continue
        en = keys[k]
        if not any('\u4e00' <= c <= '\u9fff' for c in en):
            continue          # 英文原文本身就是中文（部件键），跳过
        pe, pz = sorted(placeholders(en)), sorted(placeholders(v))
        if pe != pz:
            bad_ph.append((k, pe, pz))
    if bad_ph:
        fails.append(f'[3] {len(bad_ph)} 条占位符与原英文不一致')
        for k, pe, pz in bad_ph[:20]:
            fails.append(f'      {k}: 英{pe} vs 中{pz}')

    # 4. 富文本标签成对
    bad_tag = []
    for k, v in d.items():
        for open_tag, close_tag in TAG_PAIRS:
            # 开标签可能带属性：<color=#FFD100>、<size=30>、<color=silver>
            o = len(re.findall(rf'<{open_tag}(?:=[^>]*)?>', v))
            c = v.count(close_tag)
            if o != c:
                bad_tag.append((k, open_tag, o, c))
    if bad_tag:
        fails.append(f'[4] {len(bad_tag)} 条富文本标签不成对')
        for k, t, o, c in bad_tag[:20]:
            fails.append(f'      {k}: <{t}>×{o} vs {t}关闭×{c}')

    # 5. 部件 cfg 字段
    bad_cfg = []
    for dp, dn, fn in os.walk(os.path.join(GD, 'Parts')):
        for f in fn:
            if not f.endswith('.cfg'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, GD).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p, encoding='utf-8-sig', errors='ignore'), 1):
                m = re.match(r'\s*(title|description|manufacturer)\s*=\s*(.*)$', line)
                if m and not m.group(2).strip().startswith('#LOC_'):
                    bad_cfg.append(f'{rel}:{i} {m.group(1)} = {m.group(2).strip()[:40]}')
    if bad_cfg:
        fails.append(f'[5] {len(bad_cfg)} 个部件字段未本地化')
        for x in bad_cfg[:20]:
            fails.append(f'      {x}')

    # 6. DLL 中文
    dll = os.path.join(SRC, 'out', 'GroundConstruction.dll')
    if os.path.exists(dll):
        sys.path.insert(0, HERE)
        from us_strings import us_strings
        ss = us_strings(dll)
        cn = [s for s in ss if any('\u4e00' <= c <= '\u9fff' for c in s)]
        print(f'DLL #US 字符串: {len(ss)}，含中文: {len(cn)}')
        if cn:
            fails.append(f'[6] DLL 内含 {len(cn)} 条中文（应为 0）')
            for s in cn[:10]:
                fails.append(f'      {s[:60]}')
    else:
        warns.append('[6] 未找到编译产物，跳过 DLL 中文检查')

    # 7. KSP 特殊占位符
    bad_sp = [k for k, v in d.items() if re.search(r'<<\d+>>', v)]
    if bad_sp:
        fails.append(f'[7] {len(bad_sp)} 条含 <<N>> 特殊占位符（规范禁止）')
        for k in bad_sp[:10]:
            fails.append(f'      {k}')

    # 8. guiName 不能拼接（KSP 自动查表，拼接后整串被当键）
    bad_gui = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'Assets' in dp:
            continue
        for f in fn:
            if not f.endswith('.cs'):
                continue
            p2 = os.path.join(dp, f)
            rel = os.path.relpath(p2, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p2, encoding='utf-8-sig', errors='ignore'), 1):
                if 'guiName' in line and '#LOC' in line and '+' in line:
                    # 已用 GCLoc.Loc()/GCLoc.Cat() 包住的属正确写法（先查表再拼接）
                    if 'GCLoc.Loc(' in line or 'GCLoc.Cat(' in line:
                        continue
                    bad_gui.append(f'{rel}:{i} {line.strip()[:80]}')
    if bad_gui:
        fails.append(f'[8] {len(bad_gui)} 处 guiName 与动态值拼接（KSP 会整串当键）')
        for x in bad_gui[:20]:
            fails.append(f'      {x}')

    # 9. GCLoc.Cat 的键值不能含 {N}（Cat 只拼接不格式化）
    bad_cat = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'Assets' in dp:
            continue
        for f in fn:
            if not f.endswith('.cs'):
                continue
            p2 = os.path.join(dp, f)
            rel = os.path.relpath(p2, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p2, encoding='utf-8-sig', errors='ignore'), 1):
                for m in re.finditer(r'GCLoc\.Cat\(\s*"(#LOC_GC_[A-Za-z0-9_]+)"', line):
                    k2 = m.group(1)
                    v2 = d.get(k2, '')
                    if re.search(r'\{\d+\}', v2):
                        bad_cat.append(f'{rel}:{i} {k2} = {v2!r}')
    if bad_cat:
        fails.append(f'[9] {len(bad_cat)} 处 GCLoc.Cat 的键值含占位符（会显示字面 {{0}}）')
        for x in bad_cat[:20]:
            fails.append(f'      {x}')

    # 10. update_unfocusedRange 的参数必须是事件名原文，不能本地化
    bad_range = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'Assets' in dp:
            continue
        for f in fn:
            if not f.endswith('.cs'):
                continue
            p2 = os.path.join(dp, f)
            rel = os.path.relpath(p2, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p2, encoding='utf-8-sig', errors='ignore'), 1):
                if 'update_unfocusedRange' in line and 'GCLoc.' in line:
                    bad_range.append(f'{rel}:{i} {line.strip()[:80]}')
    if bad_range:
        fails.append(f'[10] {len(bad_range)} 处 update_unfocusedRange 参数被本地化（是 Events 索引键）')
        for x in bad_range:
            fails.append(f'      {x}')

    # 11. public const string 的值不能是本地化调用
    bad_const = []
    for dp, dn, fn in os.walk(SRC):
        if 'obj' in dp or 'Assets' in dp:
            continue
        for f in fn:
            if not f.endswith('.cs'):
                continue
            p2 = os.path.join(dp, f)
            rel = os.path.relpath(p2, SRC).replace('\\', '/')
            for i, line in enumerate(
                    io.open(p2, encoding='utf-8-sig', errors='ignore'), 1):
                if 'public const string' in line and 'GCLoc.' in line:
                    bad_const.append(f'{rel}:{i} {line.strip()[:80]}')
    if bad_const:
        fails.append(f'[11] {len(bad_const)} 处 const 常量被本地化（编译期常量，且常作 case 标签）')
        for x in bad_const:
            fails.append(f'      {x}')

    # 输出
    for w in warns:
        print(f'⚠  {w}')
    if warns:
        print()
    for f in fails:
        print(f'✗  {f}')

    if fails:
        print(f'\n=== 失败：{len(fails)} 条问题 ===')
        return 1
    print('\n=== 全部通过 ===')
    return 0


if __name__ == '__main__':
    sys.exit(main())

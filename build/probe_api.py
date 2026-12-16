# -*- coding: utf-8 -*-
"""用反射列出 KSP Assembly-CSharp 里 Localizer 类的方法签名，
以及 AT_Utils 里 Utils.Message 的重载。

用途：确认 Localizer.Format 单参数版对含 {0} 模板的行为，
以及 Utils.Message 是否内部做 string.Format。
"""
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')


def us_strings(path):
    """提取 #US 堆字符串（用于粗查）。"""
    data = open(path, 'rb').read()
    i = data.find(b'BSJB')
    if i < 0:
        return []
    import struct
    ver_len = struct.unpack_from('<I', data, i + 12)[0]
    p = i + 16 + ver_len + 2
    n = struct.unpack_from('<H', data, p)[0]
    p += 2
    streams = {}
    for _ in range(n):
        off, size = struct.unpack_from('<II', data, p)
        p += 8
        e = data.index(b'\x00', p)
        name = data[p:e].decode('ascii', 'ignore')
        p = (e + 1 + 3) & ~3
        streams[name] = (off, size)
    if '#US' not in streams:
        return []
    off, size = streams['#US']
    start, end = i + off, i + off + size
    out = []
    q = start + 1
    while q < end:
        b = data[q]
        if b & 0x80 == 0:
            ln, q = b, q + 1
        elif b & 0xC0 == 0x80:
            ln, q = ((b & 0x3F) << 8) | data[q + 1], q + 2
        elif b & 0xE0 == 0xC0:
            ln = ((b & 0x1F) << 24) | (data[q + 1] << 16) | (data[q + 2] << 8) | data[q + 3]
            q += 4
        else:
            break
        if ln == 0 or q + ln > end:
            break
        raw = data[q:q + ln]
        q += ln
        if raw and raw[-1] in (0, 1):
            raw = raw[:-1]
        if len(raw) % 2:
            raw = raw[:-1]
        try:
            s = raw.decode('utf-16-le', 'strict')
        except UnicodeDecodeError:
            continue
        if s:
            out.append(s)
    return out


def main():
    # 1) Localizer 相关字符串
    p = os.path.join(os.environ.get('KSP_DIR', r'D:\Kerbal Space Program'),
                     'KSP_x64_Data', 'Managed', 'Assembly-CSharp.dll')
    ss = us_strings(p)
    print(f'=== Assembly-CSharp #US 字符串: {len(ss)} ===')

    # 找 Localizer 类的痕迹
    loc = [s for s in ss if 'Localizer' in s or 'localization' in s.lower()]
    print(f'\n含 Localizer 的字符串 ({len(loc)}):')
    for s in loc[:30]:
        print(f'  {s[:100]!r}')

    # 找格式化失败相关的提示
    fmt = [s for s in ss if 'format' in s.lower() and len(s) < 120]
    print(f'\n含 format 的字符串 ({len(fmt)}):')
    for s in fmt[:25]:
        print(f'  {s[:100]!r}')

    # 2) AT_Utils 的 Utils.Message
    p2 = os.path.join(os.environ.get('KSP_DIR', r'D:\Kerbal Space Program'),
                      'GameData', '000_AT_Utils', 'Plugins', '000_AT_Utils.dll')
    try:
        ss2 = us_strings(p2)
        print(f'\n=== AT_Utils #US 字符串: {len(ss2)} ===')
        msg = [s for s in ss2 if 'Message' in s or 'format' in s.lower()]
        for s in msg[:20]:
            print(f'  {s[:100]!r}')
    except FileNotFoundError:
        print('AT_Utils.dll 未找到')


if __name__ == '__main__':
    sys.exit(main())

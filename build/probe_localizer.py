# -*- coding: utf-8 -*-
"""反编译 KSP Localizer 类的 Format 方法，确认单参数版的行为。

用 Mono.Cecil 风格的最小 IL 解析：只读方法签名 + 方法体里的调用，
不追求完整反编译，目的是确认：
    1. Format(string) 是否存在
    2. 它是否内部调用 string.Format
    3. 遇到未知键时的返回策略
"""
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')


def read_meta(path):
    """读 .NET 元数据表，返回 (streams, tables 起点, 表行数)。"""
    data = open(path, 'rb').read()
    i = data.find(b'BSJB')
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
        streams[name] = (i + off, size)
    return data, streams


def read_strings(data, streams):
    """读 #Strings 堆，返回偏移->字符串。"""
    if '#Strings' not in streams:
        return {}
    start, size = streams['#Strings']
    raw = data[start:start + size]
    out = {}
    p = 0
    while p < len(raw):
        e = raw.find(b'\x00', p)
        if e < 0:
            break
        out[p] = raw[p:e].decode('utf-8', 'ignore')
        p = e + 1
    return out


def main():
    path = os.path.join(os.environ.get('KSP_DIR', r'D:\Kerbal Space Program'),
                        'KSP_x64_Data', 'Managed', 'Assembly-CSharp.dll')
    data, streams = read_meta(path)
    print(f'流: {list(streams)}')

    strs = read_strings(data, streams)
    # 找所有含 Localizer 的字符串
    hits = {off: s for off, s in strs.items() if 'Localizer' in s}
    print(f'\n含 Localizer 的 #Strings 条目 ({len(hits)}):')
    for off, s in sorted(hits.items(), key=lambda x: x[1])[:30]:
        print(f'  0x{off:06x}  {s}')

    # 找 Format 相关
    fmts = {off: s for off, s in strs.items() if s in ('Format', 'FormatLocalized', 'Missed Key in:')}
    print(f'\n关键方法名条目:')
    for off, s in sorted(fmts.items(), key=lambda x: x[1]):
        print(f'  0x{off:06x}  {s}')


if __name__ == '__main__':
    sys.exit(main())

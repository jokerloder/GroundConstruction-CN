# -*- coding: utf-8 -*-
"""精确解析 .NET 程序集的 #US（用户字符串）堆，提取全部字符串常量。

为什么需要这个：strings 命令对部分 .NET 程序集失效，
而「把整个文件按 UTF-16 解码后找中文」会被二进制数据污染，
产生大量假阳性（如把 "MZ" 的字节读成「桔獩」）。

本脚本按 ECMA-335 元数据布局定位 #US 堆，逐条解出真实字符串。
"""
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')


def read_compressed_uint(data, pos):
    """读 ECMA-335 压缩无符号整数，返回 (值, 新位置)。"""
    b = data[pos]
    if b & 0x80 == 0:
        return b, pos + 1
    if b & 0xC0 == 0x80:
        return ((b & 0x3F) << 8) | data[pos + 1], pos + 2
    if b & 0xE0 == 0xC0:
        return (((b & 0x1F) << 24) | (data[pos + 1] << 16)
                | (data[pos + 2] << 8) | data[pos + 3]), pos + 4
    raise ValueError(f'非法压缩整数 @{pos}: 0x{b:02x}')


def find_streams(data):
    """返回 {流名: (偏移, 大小)}。"""
    i = data.find(b'BSJB')
    if i < 0:
        return None, None
    ver_len = struct.unpack_from('<I', data, i + 12)[0]
    p = i + 16 + ver_len
    p += 2                                    # Flags
    nstreams = struct.unpack_from('<H', data, p)[0]
    p += 2
    streams = {}
    for _ in range(nstreams):
        off, size = struct.unpack_from('<II', data, p)
        p += 8
        end = data.index(b'\x00', p)
        name = data[p:end].decode('ascii', 'ignore')
        p = end + 1
        # 名字按 4 字节对齐
        p = (p + 3) & ~3
        streams[name] = (off, size)
    return i, streams


def us_strings(path):
    """提取 #US 堆里的全部字符串。"""
    data = open(path, 'rb').read()
    base, streams = find_streams(data)
    if not streams or '#US' not in streams:
        return []
    off, size = streams['#US']
    start = base + off
    end = start + size
    out = []
    p = start + 1                             # 第 1 字节是堆头（0x00）
    while p < end:
        try:
            ln, p = read_compressed_uint(data, p)
        except (ValueError, IndexError):
            break
        if ln == 0 or p + ln > end:
            break
        raw = data[p:p + ln]
        p += ln
        # 末字节是「是否有非 ASCII 字符」标志，去掉
        if raw and raw[-1] in (0x00, 0x01):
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
    if len(sys.argv) < 2:
        print('用法: python us_strings.py <dll> [--cn-only]')
        return 2
    path = sys.argv[1]
    cn_only = '--cn-only' in sys.argv
    ss = us_strings(path)
    if cn_only:
        cn = [s for s in ss if any('\u4e00' <= c <= '\u9fff' for c in s)]
        print(f'#US 字符串总数: {len(ss)}')
        print(f'含中文的: {len(cn)}')
        for s in cn:
            print(f'  {s}')
        return 0
    print(f'#US 字符串总数: {len(ss)}')
    for s in ss:
        print(repr(s))
    return 0


if __name__ == '__main__':
    sys.exit(main())

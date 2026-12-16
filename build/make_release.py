# -*- coding: utf-8 -*-
"""组装发布包。

从 src/GC 同步到 release/GameData/GroundConstruction/：
    - 编译产物 GroundConstruction.dll
    - 词典 zh-cn.cfg
    - 所有 .cfg（部件定义）
    - 资源文件（png/mu/bundle 等，从 src 复制）

release/ 不入库（见 .gitignore），只用于打 zip 发布。

用法：
    python build/make_release.py            # 组装
    python build/make_release.py --check    # 只检查是否同步
    python build/make_release.py --zip      # 组装并打 zip
"""
import argparse
import io
import os
import shutil
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SRC_GD = os.path.join(ROOT, 'src', 'GC', 'GameData', 'GroundConstruction')
DLL_SRC = os.path.join(ROOT, 'src', 'GC', 'out', 'GroundConstruction.dll')
REL = os.path.join(ROOT, 'release')
REL_GD = os.path.join(REL, 'GameData', 'GroundConstruction')

# 这些文件从 src 的 GameData 复制
COPY_ALL = True


def sync_tree(check_only):
    """把 src 的 GameData 全量同步到 release。"""
    if not os.path.isdir(SRC_GD):
        print(f'✗ 源目录不存在: {SRC_GD}')
        return False

    copied = 0
    skipped = 0
    for root, dirs, files in os.walk(SRC_GD):
        rel = os.path.relpath(root, SRC_GD)
        dst_dir = os.path.join(REL_GD, rel) if rel != '.' else REL_GD
        if not check_only:
            os.makedirs(dst_dir, exist_ok=True)
        for f in files:
            src_f = os.path.join(root, f)
            dst_f = os.path.join(dst_dir, f)
            same = (os.path.exists(dst_f)
                    and os.path.getsize(src_f) == os.path.getsize(dst_f))
            if same:
                skipped += 1
                continue
            if not check_only:
                shutil.copy2(src_f, dst_f)
            copied += 1
    return copied, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--zip', action='store_true')
    args = ap.parse_args()

    if not os.path.exists(DLL_SRC):
        print(f'✗ DLL 不存在，先编译: {DLL_SRC}')
        return 1

    print(f'源:      {SRC_GD}')
    print(f'DLL:     {DLL_SRC} ({os.path.getsize(DLL_SRC)} B)')
    print(f'目标:    {REL_GD}')
    print()

    result = sync_tree(args.check)
    if not result:
        return 1
    copied, skipped = result

    # 单独确认 DLL（它不在 GameData 源里）
    dll_dst = os.path.join(REL_GD, 'Plugins', 'GroundConstruction.dll')
    dll_same = (os.path.exists(dll_dst)
                and os.path.getsize(dll_dst) == os.path.getsize(DLL_SRC))
    if not dll_same:
        if not args.check:
            os.makedirs(os.path.dirname(dll_dst), exist_ok=True)
            shutil.copy2(DLL_SRC, dll_dst)
        print(f'DLL: {"已同步" if not args.check else "需更新"}')
    else:
        print('DLL: 已是最新')

    # 统计
    n_files = sum(len(fs) for _, _, fs in os.walk(REL_GD))
    total = sum(os.path.getsize(os.path.join(r, f))
                for r, _, fs in os.walk(REL_GD) for f in fs)
    print(f'\nrelease: {n_files} 个文件, {total / 1048576:.1f} MB')
    print(f'本次{"需更新" if args.check else "已同步"}: {copied} 个, 跳过 {skipped} 个')

    if args.check:
        return 0 if (copied == 0 and dll_same) else 2

    # 校验词典与 DLL
    dict_p = os.path.join(REL_GD, 'Localization', 'zh-cn.cfg')
    if os.path.exists(dict_p):
        n_keys = sum(1 for l in io.open(dict_p, encoding='utf-8-sig', errors='ignore')
                     if l.strip().startswith('#LOC'))
        print(f'词典: {n_keys} 条')

    if args.zip:
        ver = 'v2.7.1-cn.1'
        zip_path = os.path.join(ROOT, f'GroundConstruction-CN-{ver}.zip')
        print(f'\n打包: {zip_path}')
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, dirs, files in os.walk(REL):
                for f in files:
                    p = os.path.join(root, f)
                    arc = os.path.relpath(p, REL)
                    z.write(p, arc)
        size = os.path.getsize(zip_path)
        print(f'完成: {size / 1048576:.1f} MB')

    return 0


if __name__ == '__main__':
    sys.exit(main())

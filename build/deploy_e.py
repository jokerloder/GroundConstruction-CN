# -*- coding: utf-8 -*-
"""部署到 E 盘测试环境。

用法：
    python deploy_e.py            部署
    python deploy_e.py --check    只检查，不写入

处理文件锁：如果 KSP 正在运行，DLL 会被锁定，脚本会明确报告并退出，
不会静默失败。
"""
import argparse
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 可通过环境变量 KSP_DIR 覆盖（指向 KSP 安装目录）
KSP_DIR = os.environ.get('KSP_DIR', r'E:\Kerbal Space Program')
E_GD = os.path.join(KSP_DIR, 'GameData', 'GroundConstruction')

FILES = [
    # (源, 目标, 说明)
    (os.path.join(ROOT, 'src', 'GC', 'out', 'GroundConstruction.dll'),
     os.path.join(E_GD, 'Plugins', 'GroundConstruction.dll'),
     'DLL'),
    (os.path.join(ROOT, 'src', 'GC', 'GameData', 'GroundConstruction',
                  'Localization', 'zh-cn.cfg'),
     os.path.join(E_GD, 'Localization', 'zh-cn.cfg'),
     '词典'),
]


def ksp_running():
    try:
        out = subprocess.run(['tasklist'], capture_output=True, text=True,
                             encoding='gbk', errors='ignore').stdout
        return 'KSP_x64.exe' in out
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()

    running = ksp_running()
    print(f'KSP 运行中: {"是（DLL 会被锁定）" if running else "否"}')
    print()

    ok = True
    for src, dst, label in FILES:
        if not os.path.exists(src):
            print(f'✗ {label}: 源文件不存在 {src}')
            ok = False
            continue
        ssize = os.path.getsize(src)
        dsize = os.path.getsize(dst) if os.path.exists(dst) else -1
        same = (ssize == dsize and dsize > 0)
        print(f'{label}:')
        print(f'  源: {src} ({ssize} B)')
        print(f'  目标: {dst} ({dsize} B)')
        print(f'  状态: {"已是最新" if same else "需更新"}')

        if args.check or same:
            continue
        if label == 'DLL' and running:
            print(f'  ⚠ 跳过：KSP 运行中，DLL 被锁定')
            ok = False
            continue
        try:
            shutil.copy2(src, dst)
            print(f'  ✓ 已部署')
        except OSError as e:
            print(f'  ✗ 失败: {e}')
            ok = False
        print()

    if ok:
        print('=== 全部就绪 ===')
        return 0
    print('=== 未完成，见上方说明 ===')
    return 1


if __name__ == '__main__':
    sys.exit(main())

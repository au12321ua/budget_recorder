#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本 - 将记账程序打包为Windows可执行文件
"""

import os
import subprocess
import sys
import shutil


def check_pyinstaller():
    """检查是否安装了pyinstaller"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_pyinstaller():
    """安装pyinstaller"""
    print("正在安装pyinstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("pyinstaller安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"安装pyinstaller失败: {e}")
        return False


def build_exe():
    """构建exe文件"""
    print("开始构建exe文件...")

    # 清理之前的构建文件
    if os.path.exists("build"):
        print("清理build目录...")
        shutil.rmtree("build")

    if os.path.exists("dist"):
        print("清理dist目录...")
        shutil.rmtree("dist")

    # 构建命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包为单个exe文件
        "--name", "budget",  # 输出文件名
        "--clean",  # 清理临时文件
        "budget.py"
    ]

    try:
        print("执行打包命令...")
        subprocess.check_call(cmd)
        print("打包成功!")

        # 检查输出文件
        exe_path = os.path.join("dist", "budget.exe")
        if os.path.exists(exe_path):
            file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
            print(f"\n生成的可执行文件: {exe_path}")
            print(f"文件大小: {file_size:.2f} MB")

            print("\n使用方法:")
            print("1. 将 budget.exe 复制到任意目录")
            print("2. 在命令行中运行: budget --help")
            print("3. 数据会自动保存在 %APPDATA%/.budget/budget_data.json 中")
        else:
            print("错误: 未找到生成的可执行文件")

    except subprocess.CalledProcessError as e:
        print(f"打包失败: {e}")
        return False

    return True


def main():
    """主函数"""
    print("=" * 60)
    print("记账程序打包工具")
    print("=" * 60)

    # 检查pyinstaller
    if not check_pyinstaller():
        print("未检测到pyinstaller")
        choice = input("是否安装pyinstaller? (y/N): ")
        if choice.lower() == 'y':
            if not install_pyinstaller():
                print("请手动安装pyinstaller: pip install pyinstaller")
                return
        else:
            print("请先安装pyinstaller: pip install pyinstaller")
            return

    # 检查主程序文件
    if not os.path.exists("budget.py"):
        print("错误: 未找到 budget.py 文件")
        return

    # 开始构建
    print("\n准备构建...")
    print(f"Python解释器: {sys.executable}")
    print(f"主程序文件: {os.path.abspath('budget.py')}")

    choice = input("\n开始构建? (Y/n): ")
    if choice.lower() not in ('', 'y', 'yes'):
        print("取消构建")
        return

    if build_exe():
        print("\n构建完成!")
    else:
        print("\n构建失败!")


if __name__ == "__main__":
    main()
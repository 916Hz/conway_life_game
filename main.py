#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
康威生命游戏 - 主程序入口
Conway's Game of Life

作者: SOLO AI Assistant
版本: 1.0
日期: 2026-05-14

使用方法:
    python main.py

操作说明:
    鼠标左键: 切换格子状态
    空格键: 开始/暂停游戏
    N键: 单步执行
    R键: 重置游戏
    +/-键: 调节速度
    ESC键: 返回主菜单
"""

import sys
import tkinter as tk
from tkinter import messagebox

# 检查Python版本
if sys.version_info < (3, 6):
    print("错误: 需要Python 3.6或更高版本")
    sys.exit(1)

# 导入游戏模块
try:
    from game_ui import GameUI
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保所有游戏模块文件都在同一目录下")
    sys.exit(1)


def main():
    """主函数"""
    print("=" * 50)
    print("  康威生命游戏 - Conway's Game of Life")
    print("=" * 50)
    print()
    print("正在启动游戏...")
    print()

    try:
        # 创建主窗口
        root = tk.Tk()

        # 设置窗口图标（如果有的话）
        try:
            root.iconbitmap('icon.ico')
        except:
            pass

        # 创建游戏UI
        app = GameUI(root)

        # 窗口关闭处理
        def on_closing():
            if messagebox.askokcancel("退出", "确定要退出游戏吗？"):
                root.destroy()

        root.protocol("WM_DELETE_WINDOW", on_closing)

        # 运行主循环
        print("游戏已启动，请享受游戏！")
        print()
        print("快捷键:")
        print("  空格键 - 开始/暂停")
        print("  N键    - 单步执行")
        print("  R键    - 重置游戏")
        print("  +/-键  - 调节速度")
        print("  ESC键  - 返回主菜单")
        print()

        root.mainloop()

    except tk.TclError as e:
        print(f"图形界面错误: {e}")
        print("请确保您的系统支持图形界面")
        sys.exit(1)

    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
#第一次修改
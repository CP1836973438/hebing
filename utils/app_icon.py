"""应用图标：开发/打包路径解析 + Windows 任务栏 WM_SETICON。"""
from __future__ import annotations

import ctypes
import os
import sys

from PyQt6.QtGui import QIcon


class DwmMargins(ctypes.Structure):
    """DWMWA frame margins（无边框窗口毛玻璃）。"""
    _fields_ = [
        ("leftWidth", ctypes.c_int),
        ("rightWidth", ctypes.c_int),
        ("topHeight", ctypes.c_int),
        ("bottomHeight", ctypes.c_int),
    ]


def resource_path(name: str) -> str:
    """开发目录与 PyInstaller 打包后均可定位资源。"""
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def load_app_icon(name: str = "hb.ico") -> QIcon:
    path = resource_path(name)
    icon = QIcon(path)
    return icon


def apply_win32_taskbar_icon(widget, ico_path: str) -> None:
    """无边框/半透明窗口下，向 HWND 显式设置大小图标，保证任务栏显示。"""
    if sys.platform != "win32" or not ico_path or not os.path.isfile(ico_path):
        return
    try:
        hwnd = int(widget.winId())
        if not hwnd:
            return

        user32 = ctypes.windll.user32
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        WM_SETICON = 0x0080
        ICON_SMALL = 0
        ICON_BIG = 1

        # 按任务栏常用尺寸从 ICO 加载，避免只有 256 时缩放失败
        h_small = user32.LoadImageW(
            None, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE
        )
        h_big = user32.LoadImageW(
            None, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE
        )
        if h_small:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, h_small)
        if h_big:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, h_big)
    except Exception:
        pass

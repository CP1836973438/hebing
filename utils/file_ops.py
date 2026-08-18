import os
import subprocess
import sys


def open_path(path):
    """打开文件或文件夹，兼容 Windows / macOS / Linux。"""
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.run(["open", path], check=False)
    else:
        subprocess.run(["xdg-open", path], check=False)


def reveal_in_explorer(path):
    """在文件管理器中定位并高亮选中文件。"""
    if sys.platform == "win32":
        subprocess.run(["explorer", f"/select,{os.path.normpath(path)}"],
                       check=False)
    elif sys.platform == "darwin":
        subprocess.run(["open", "-R", path], check=False)
    else:
        subprocess.run(["xdg-open", os.path.dirname(path)], check=False)

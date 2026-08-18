#!/usr/bin/env python3
import ctypes
import os
import sys

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtWidgets import QApplication, QMessageBox

from ui.vm.main_vm import MainVM
from utils.app_icon import apply_win32_taskbar_icon, load_app_icon, resource_path
from version import __version__


def qml_root() -> str:
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, "qml")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "qml")


def main():
    # Windows 原生 Quick Controls 插件在部分环境会缺 DLL，统一走 Basic 样式
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")

    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Hebing.ExcelMerger"
            )
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("Excel 多副表智能整合系统")
    app.setApplicationVersion(__version__)
    icon = load_app_icon("hb.ico")
    if not icon.isNull():
        app.setWindowIcon(icon)

    engine = QQmlApplicationEngine(app)
    qml_dir = qml_root()
    # qml/Hebing/qmldir → import Hebing 1.0
    engine.addImportPath(qml_dir)

    vm = MainVM(engine, parent=app)
    # 强引用，避免退出过程中被提前回收导致 QML 读到 null
    app._hebing_engine = engine
    app._hebing_vm = vm
    engine.rootContext().setContextProperty("appVm", vm)

    main_qml = os.path.join(qml_dir, "MainWindow.qml")
    engine.load(QUrl.fromLocalFile(main_qml))
    if not engine.rootObjects():
        QMessageBox.critical(None, "启动失败", f"无法加载界面：\n{main_qml}")
        return 1

    root = engine.rootObjects()[0]
    if not icon.isNull():
        root.setIcon(icon)
    apply_win32_taskbar_icon(root, resource_path("hb.ico"))

    code = app.exec()
    return code


if __name__ == "__main__":
    sys.exit(main())

"""主窗口 ViewModel：文件列表、合并流程、窗口控制。"""
from __future__ import annotations

import os
import sys

from PyQt6.QtCore import (
    QObject, QUrl, QTimer, pyqtSignal, pyqtSlot, pyqtProperty,
)
from PyQt6.QtQml import QQmlComponent
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox

from ui.vm.models import DictListModel
from ui.vm.preview_vm import PreviewVM
from utils.app_icon import DwmMargins, apply_win32_taskbar_icon, resource_path
from utils.file_ops import open_path, reveal_in_explorer
from version import __version__
from workers.merge_worker import MergeWorker


class MainVM(QObject):
    titleChanged = pyqtSignal()
    logTextChanged = pyqtSignal()
    mergeBusyChanged = pyqtSignal()
    mergeButtonTextChanged = pyqtSignal()
    appendSourceChanged = pyqtSignal()
    autoFitChanged = pyqtSignal()
    doneCardVisibleChanged = pyqtSignal()
    doneCardMessageChanged = pyqtSignal()
    alertRequested = pyqtSignal(str, str)  # title, message

    def __init__(self, engine, parent=None):
        super().__init__(parent)
        self._engine = engine
        self._files: list[str] = []
        self._log = (
            "✨ 系统就绪。支持点击「浏览选择」或直接拖入 Excel 文件。\n"
            "   点击「预览选列 · 开始整合」可选择副表、列，并配置去重与多条件排序。"
        )
        self._merge_busy = False
        self._merge_button_text = "⚡ 预览选列 · 开始整合"
        self._append_source = True
        self._auto_fit = True
        self._done_visible = False
        self._done_message = ""
        self._done_path = ""
        self._worker = None
        self._preview_vm = None
        self._preview_win = None
        self._icon_path = resource_path("hb.ico")
        self._window = None

        self._file_model = DictListModel(["path", "name", "selected"], self)

    @pyqtProperty(QObject, constant=True)
    def fileModel(self):
        return self._file_model

    # ── properties ────────────────────────────────────────────────────
    @pyqtProperty(str, notify=titleChanged)
    def title(self):
        n = len(self._files)
        if n:
            return f"Excel 多副表智能整合系统  (已导入 {n} 个文件)  v{__version__}"
        return f"Excel 多副表智能整合系统  v{__version__}"

    @pyqtProperty(str, constant=True)
    def version(self):
        return __version__

    @pyqtProperty(str, notify=logTextChanged)
    def logText(self):
        return self._log

    @pyqtProperty(bool, notify=mergeBusyChanged)
    def mergeBusy(self):
        return self._merge_busy

    @pyqtProperty(str, notify=mergeButtonTextChanged)
    def mergeButtonText(self):
        return self._merge_button_text

    @pyqtProperty(bool, notify=appendSourceChanged)
    def appendSource(self):
        return self._append_source

    @appendSource.setter
    def appendSource(self, v):
        v = bool(v)
        if self._append_source != v:
            self._append_source = v
            self.appendSourceChanged.emit()

    @pyqtProperty(bool, notify=autoFitChanged)
    def autoFit(self):
        return self._auto_fit

    @autoFit.setter
    def autoFit(self, v):
        v = bool(v)
        if self._auto_fit != v:
            self._auto_fit = v
            self.autoFitChanged.emit()

    @pyqtProperty(bool, notify=doneCardVisibleChanged)
    def doneCardVisible(self):
        return self._done_visible

    @pyqtProperty(str, notify=doneCardMessageChanged)
    def doneCardMessage(self):
        return self._done_message

    # ── window hooks ──────────────────────────────────────────────────
    @pyqtSlot(QObject)
    def bindWindow(self, window):
        self._window = window
        QTimer.singleShot(0, self._apply_native_chrome)
        QTimer.singleShot(200, self._apply_native_chrome)

    def _apply_native_chrome(self):
        if self._window is None:
            return
        try:
            apply_win32_taskbar_icon(self._window, self._icon_path)
            self._enable_blur(self._window)
            self._enable_round_corners(self._window)
        except Exception:
            pass

    @staticmethod
    def _enable_round_corners(window):
        """Windows 11：系统级圆角，避免透明无边框窗口四角发方。"""
        if sys.platform != "win32":
            return
        try:
            import ctypes
            hwnd = int(window.winId())
            # DWMWA_WINDOW_CORNER_PREFERENCE = 33, DWMWCP_ROUND = 2
            pref = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
        except Exception:
            pass

    def _enable_blur(self, window):
        if sys.platform != "win32":
            return
        try:
            import ctypes

            class ACCENTPOLICY(ctypes.Structure):
                _fields_ = [
                    ("AccentState", ctypes.c_uint),
                    ("AccentFlags", ctypes.c_uint),
                    ("GradientColor", ctypes.c_uint),
                    ("AnimationId", ctypes.c_uint),
                ]

            class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
                _fields_ = [
                    ("Attribute", ctypes.c_uint),
                    ("Data", ctypes.POINTER(ACCENTPOLICY)),
                    ("SizeOfData", ctypes.c_uint),
                ]

            hwnd = int(window.winId())
            m = DwmMargins()
            m.leftWidth = m.rightWidth = m.topHeight = m.bottomHeight = -1
            ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(m))
            accent = ACCENTPOLICY()
            accent.AccentState = 3
            wca = WINDOWCOMPOSITIONATTRIBDATA()
            wca.Attribute = 19
            wca.SizeOfData = ctypes.sizeof(accent)
            wca.Data = ctypes.pointer(accent)
            ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(wca))
        except Exception:
            pass

    @pyqtSlot()
    def minimizeWindow(self):
        if self._window is not None:
            self._window.showMinimized()

    @pyqtSlot()
    def closeWindow(self):
        self._close_preview()
        # 先藏窗，打断动画绑定，再延迟退出，避免 teardown 时 appVm 已空仍被求值
        if self._window is not None:
            try:
                self._window.setProperty("visible", False)
            except Exception:
                pass
        app = QApplication.instance()
        if app:
            QTimer.singleShot(0, app.quit)

    # ── file list ─────────────────────────────────────────────────────
    def _file_row(self, path: str, selected: bool = False):
        return {"path": path, "name": os.path.basename(path), "selected": selected}

    def _notify_files_changed(self):
        self.titleChanged.emit()

    def _append_log(self, line: str):
        self._log = (self._log + "\n" + line) if self._log else line
        self.logTextChanged.emit()

    @pyqtSlot()
    def browseFiles(self):
        parent = None
        files, _ = QFileDialog.getOpenFileNames(
            parent, "选择待合并的 Excel 文件", "", "Excel 文件 (*.xlsx *.xls)")
        added = False
        for f in files:
            if f not in self._files:
                self._files.append(f)
                self._file_model.append_row(self._file_row(f))
                self._append_log(f"【手动添加】{f}")
                added = True
        if added:
            self._notify_files_changed()

    @pyqtSlot("QVariantList")
    def addDroppedFiles(self, urls):
        added = 0
        for item in urls:
            path = self._coerce_local_path(item)
            if not path:
                continue
            if not path.lower().endswith((".xlsx", ".xls")):
                self._append_log(f"【错误】{os.path.basename(path)} 不是合法的 Excel 文件")
                continue
            if path not in self._files:
                self._files.append(path)
                self._file_model.append_row(self._file_row(path))
                self._append_log(f"【拖拽成功】已添加：{path}")
                added += 1
        if added:
            self._notify_files_changed()

    @staticmethod
    def _coerce_local_path(item) -> str:
        if item is None:
            return ""
        if isinstance(item, QUrl):
            local = item.toLocalFile()
            return os.path.normpath(local) if local else ""
        text = str(item).strip()
        if not text:
            return ""
        if text.startswith("file:"):
            local = QUrl(text).toLocalFile()
            if local:
                return os.path.normpath(local)
        # 兼容裸路径 / 已解码路径
        text = text.replace("file:///", "").replace("file://", "")
        if sys.platform == "win32" and text.startswith("/") and len(text) > 2 and text[2] == ":":
            text = text[1:]
        return os.path.normpath(text)

    @pyqtSlot(int, bool)
    def setFileSelected(self, index: int, selected: bool):
        self._file_model.set_field(index, "selected", selected)

    @pyqtSlot()
    def removeSelectedFiles(self):
        removed = False
        for i in range(len(self._files) - 1, -1, -1):
            row = self._file_model.row_at(i)
            if row and row.get("selected"):
                self._files.pop(i)
                self._file_model.remove_row(i)
                removed = True
        if removed:
            self._notify_files_changed()
            self._append_log("【配置变更】已移除选中文件。")

    @pyqtSlot()
    def clearFiles(self):
        self._files.clear()
        self._file_model.reset_rows([])
        self._notify_files_changed()
        self._append_log("【配置变更】文件列表已清空。")

    @pyqtSlot(int)
    def removeFileAt(self, index: int):
        if not (0 <= index < len(self._files)):
            return
        path = self._files.pop(index)
        self._file_model.remove_row(index)
        self._notify_files_changed()
        self._append_log(f"【配置变更】已移除：{os.path.basename(path)}")

    @pyqtSlot(int)
    def openFileFolder(self, index: int):
        if not (0 <= index < len(self._files)):
            return
        folder = os.path.dirname(self._files[index])
        if os.path.isdir(folder):
            open_path(folder)

    @pyqtSlot(int)
    def moveFileFront(self, index: int):
        if index <= 0 or index >= len(self._files):
            return
        path = self._files.pop(index)
        self._files.insert(0, path)
        self._file_model.move_row(index, 0)
        self._append_log(f"【顺序调整】{os.path.basename(path)} 已移到最前")

    @pyqtSlot(int)
    def moveFileBack(self, index: int):
        if index < 0 or index >= len(self._files) - 1:
            return
        path = self._files.pop(index)
        self._files.append(path)
        self._file_model.move_row(index, len(self._files) - 1)
        self._append_log(f"【顺序调整】{os.path.basename(path)} 已移到最后")

    @pyqtSlot()
    def openDoneFile(self):
        if self._done_path:
            open_path(self._done_path)

    @pyqtSlot()
    def openDoneFolder(self):
        if self._done_path:
            reveal_in_explorer(self._done_path)

    # ── merge flow ────────────────────────────────────────────────────
    @pyqtSlot()
    def startMerge(self):
        if not self._files:
            self.alertRequested.emit("警告", "请先添加需要合并的 Excel 文件！")
            return
        if self._worker and self._worker.isRunning():
            self.alertRequested.emit("提示", "正在合并中，请稍候完成后再试。")
            return
        self._open_preview()

    def _open_preview(self):
        self._close_preview()
        self._preview_vm = PreviewVM(self._files, self)
        self._preview_vm.accepted.connect(self._on_preview_accepted)
        self._preview_vm.rejected.connect(self._close_preview)
        self._preview_vm.toast.connect(self.alertRequested)

        self._engine.rootContext().setContextProperty("previewVm", self._preview_vm)
        qml_path = os.path.join(self._qml_dir(), "PreviewWindow.qml")
        component = QQmlComponent(self._engine, QUrl.fromLocalFile(qml_path))
        if component.status() != QQmlComponent.Status.Ready:
            self.alertRequested.emit("错误", component.errorString())
            return
        self._preview_win = component.create(self._engine.rootContext())
        if self._preview_win is None:
            self.alertRequested.emit("错误", "无法创建预览窗口")
            return
        self._preview_win.setProperty("visible", True)
        QTimer.singleShot(0, lambda: self._enable_round_corners(self._preview_win))
        QTimer.singleShot(0, lambda: apply_win32_taskbar_icon(
            self._preview_win, self._icon_path))

    def _qml_dir(self) -> str:
        if getattr(sys, "frozen", False):
            return os.path.join(sys._MEIPASS, "qml")
        # ui/vm/main_vm.py → 项目根/qml
        root = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        return os.path.join(root, "qml")

    def _close_preview(self):
        if self._preview_win is not None:
            try:
                self._preview_win.setProperty("visible", False)
                self._preview_win.deleteLater()
            except Exception:
                pass
            self._preview_win = None
        self._preview_vm = None

    def _on_preview_accepted(self):
        if not self._preview_vm:
            return
        selections, dedupe_col, sort_rules = self._preview_vm.take_result()
        self._close_preview()
        if not selections:
            self.alertRequested.emit("警告", "没有选中任何副表或列，请检查配置。")
            return

        save_path, selected_filter = QFileDialog.getSaveFileName(
            None, "选择保存路径", "", "Excel 工作簿 (*.xlsx);;PNG 图片 (*.png)")
        if not save_path:
            return
        ext = os.path.splitext(save_path)[1].lower()
        if ext == ".png":
            output_format = "png"
        elif ext == ".xlsx":
            output_format = "excel"
        else:
            output_format = "png" if "PNG" in selected_filter else "excel"
            save_path += ".png" if output_format == "png" else ".xlsx"

        self._set_busy(True)
        self._done_visible = False
        self.doneCardVisibleChanged.emit()
        self._append_log("─" * 50)
        self._append_log("⏳ 开始合并，后台处理中，界面保持响应...")

        self._worker = MergeWorker(
            selections, dedupe_col, sort_rules, save_path,
            output_format, self._append_source, self._auto_fit,
        )
        self._worker.log.connect(self._append_log)
        self._worker.done.connect(self._on_merge_done)
        self._worker.error.connect(self._on_merge_error)
        self._worker.start()

    def _set_busy(self, busy: bool):
        self._merge_busy = busy
        self._merge_button_text = (
            "⏳ 合并中，请稍候..." if busy else "⚡ 预览选列 · 开始整合"
        )
        self.mergeBusyChanged.emit()
        self.mergeButtonTextChanged.emit()

    def _on_merge_done(self, save_path, rows, cols):
        self._append_log("─" * 50)
        self._append_log(f"🎉 合并完成！共 {rows} 行 · {cols} 列")
        self._append_log(f"💾 已保存至：{save_path}")
        self._append_log("─" * 50)
        self._done_path = save_path
        self._done_message = f"🎉  合并完成 · {os.path.basename(save_path)}"
        self._done_visible = True
        self.doneCardMessageChanged.emit()
        self.doneCardVisibleChanged.emit()
        self._set_busy(False)
        if self._worker:
            self._worker.deleteLater()
            self._worker = None

    def _on_merge_error(self, msg):
        self._append_log(f"❌ 错误：{msg}")
        self.alertRequested.emit("运行错误", f"发生错误：\n{msg}")
        self._set_busy(False)
        if self._worker:
            self._worker.deleteLater()
            self._worker = None

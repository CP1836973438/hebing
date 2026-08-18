import ctypes
import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from ui.styles import style_combo_popup


class SortRuleRow(QWidget):
    """单行排序条件：列名 + 方向（模式由主列统一控制）。"""

    def __init__(self, index, on_remove, on_change, parent=None):
        super().__init__(parent)
        self._index = index
        self._on_remove = on_remove
        self._on_change = on_change

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)

        self.lbl_priority = QLabel(f"条件 {index}")
        self.lbl_priority.setFixedWidth(52)
        self.lbl_priority.setStyleSheet(
            "font-family:'Microsoft YaHei';font-size:11px;color:#636366;background:transparent;")

        self.combo_col = QComboBox()
        self.combo_col.setMinimumWidth(200)
        style_combo_popup(self.combo_col)
        self.combo_dir = QComboBox()
        self.combo_dir.setMinimumWidth(72)
        self.combo_dir.addItems(["升序", "降序"])
        style_combo_popup(self.combo_dir)

        btn_remove = QPushButton("删除")
        btn_remove.setObjectName("small")
        btn_remove.setFixedWidth(52)
        btn_remove.clicked.connect(lambda: self._on_remove(self))

        row.addWidget(self.lbl_priority)
        row.addWidget(QLabel("列"))
        row.addWidget(self.combo_col, stretch=1)
        row.addWidget(QLabel("方向"))
        row.addWidget(self.combo_dir)
        row.addStretch()
        row.addWidget(btn_remove)

        self.combo_col.currentIndexChanged.connect(self._on_change)
        self.combo_dir.currentIndexChanged.connect(self._on_change)

    def set_index(self, index):
        self._index = index
        self.lbl_priority.setText(f"条件 {index}")

    def set_enabled_state(self, enabled):
        for w in (self.combo_col, self.combo_dir):
            w.setEnabled(enabled)

    def set_columns(self, cols, preserve=None):
        current = preserve or self.combo_col.currentText()
        self.combo_col.blockSignals(True)
        self.combo_col.clear()
        self.combo_col.addItems(cols)
        idx = self.combo_col.findText(current)
        if idx >= 0:
            self.combo_col.setCurrentIndex(idx)
        elif cols:
            self.combo_col.setCurrentIndex(0)
        self.combo_col.blockSignals(False)

    def get_rule(self):
        col = self.combo_col.currentText()
        if not col:
            return None
        asc = self.combo_dir.currentIndex() == 0
        return (col, asc)

    def snapshot(self):
        return {
            "col": self.combo_col.currentText(),
            "dir": self.combo_dir.currentIndex(),
        }

    def restore(self, snap, cols):
        self.set_columns(cols, preserve=snap.get("col"))
        if snap.get("dir") in (0, 1):
            self.combo_dir.setCurrentIndex(snap["dir"])


class MARGINS(ctypes.Structure):
    _fields_ = [                          # 修复：原版少了下划线后缀
        ("leftWidth",   ctypes.c_int),
        ("rightWidth",  ctypes.c_int),
        ("topHeight",   ctypes.c_int),
        ("bottomHeight",ctypes.c_int),
    ]


# ── 拖放容器 ─────────────────────────────────────────────────────────────
class DragDropWidget(QWidget):
    def __init__(self, file_list, log_text, file_list_data, counter_callback=None):
        super().__init__()
        self.file_list       = file_list
        self.log_text        = log_text
        self.file_list_data  = file_list_data
        self.counter_callback = counter_callback
        self.setAcceptDrops(True)
        self.setStyleSheet("""
            QWidget {
                border: 2px dashed rgba(180,180,180,0.4);
                border-radius: 8px;
                background-color: rgba(240,240,245,0.3);
            }
        """)
        layout = QVBoxLayout(self)
        layout.addWidget(self.file_list)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        added = 0
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.endswith((".xlsx", ".xls")):
                if path not in self.file_list_data:
                    self.file_list_data.append(path)
                    self.file_list.addItem(f"📄  {os.path.basename(path)}")
                    if self.log_text:
                        self.log_text.append(f"【拖拽成功】已添加：{path}")
                    added += 1
            else:
                if self.log_text:
                    self.log_text.append(f"【错误】{os.path.basename(path)} 不是合法的 Excel 文件")
        if added and self.counter_callback:
            self.counter_callback()


# ── 预览配置对话框 ────────────────────────────────────────────────────────

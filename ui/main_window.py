import ctypes
import os
import sys

from PyQt6.QtCore import QEvent, QPoint, Qt
from PyQt6.QtWidgets import (
    QAbstractItemView, QCheckBox, QDialog, QFileDialog, QGroupBox, QHBoxLayout,
    QLabel, QListWidget, QMainWindow, QMenu, QMessageBox, QPushButton, QSizePolicy,
    QTextEdit, QVBoxLayout, QWidget,
)

from ui.preview_dialog import PreviewDialog
from ui.styles import _indicator_stylesheet
from ui.widgets import DragDropWidget, MARGINS
from utils.app_icon import apply_win32_taskbar_icon
from utils.file_ops import open_path, reveal_in_explorer
from version import __version__
from workers.merge_worker import MergeWorker


class ExcelMergerWindow(QMainWindow):
    def __init__(self, icon_path: str | None = None):
        super().__init__()
        self._icon_path = icon_path
        self.setWindowTitle(f"Excel 多文件多副表智能合并工具  v{__version__}")
        self.setGeometry(100, 100, 660, 600)
        # 无边框 + 最小化按钮：任务栏点击可最小化/还原
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowSystemMenuHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.enable_blur()
        if self._icon_path:
            apply_win32_taskbar_icon(self, self._icon_path)

        self.dragging      = False
        self.drag_position = QPoint()
        self.merge_files   = []
        self._worker       = None

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setSpacing(16)
        self.layout.setContentsMargins(20, 20, 20, 20)

        self.create_title_bar()
        self.create_merge_group()
        self.create_options_group()
        self.create_log_group()

    def showEvent(self, event):
        super().showEvent(event)
        if self._icon_path:
            apply_win32_taskbar_icon(self, self._icon_path)

    def changeEvent(self, event):
        """任务栏图标点击最小化后，再次点击时确保窗口前置显示。"""
        if (
            event.type() == QEvent.Type.WindowStateChange
            and event.oldState() & Qt.WindowState.WindowMinimized
            and not self.isMinimized()
        ):
            self.show()
            self.raise_()
            self.activateWindow()
            if self._icon_path:
                apply_win32_taskbar_icon(self, self._icon_path)
        super().changeEvent(event)

    def enable_blur(self):
        if sys.platform == "win32":
            try:
                class ACCENTPOLICY(ctypes.Structure):
                    _fields_ = [                  # 修复：原版 _fields 缺下划线
                        ("AccentState",   ctypes.c_uint),
                        ("AccentFlags",   ctypes.c_uint),
                        ("GradientColor", ctypes.c_uint),
                        ("AnimationId",   ctypes.c_uint),
                    ]
                class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
                    _fields_ = [                  # 修复：同上
                        ("Attribute",  ctypes.c_uint),
                        ("Data",       ctypes.POINTER(ACCENTPOLICY)),
                        ("SizeOfData", ctypes.c_uint),
                    ]
                hwnd = self.winId().__int__()
                m = MARGINS()
                m.leftWidth = m.rightWidth = m.topHeight = m.bottomHeight = -1
                ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(m))
                accent = ACCENTPOLICY()
                accent.AccentState = 3
                wca = WINDOWCOMPOSITIONATTRIBDATA()
                wca.Attribute  = 19
                wca.SizeOfData = ctypes.sizeof(accent)
                wca.Data       = ctypes.pointer(accent)
                ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(wca))
            except Exception:
                pass
        self.setStyleSheet("background-color: rgba(255,255,255,0.82); border-radius: 16px;")

    def create_title_bar(self):
        self.title_bar_widget = QWidget()
        self.title_bar_widget.setFixedHeight(45)
        self.title_bar_widget.setStyleSheet("""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 rgba(245,245,247,0.6), stop:1 rgba(235,235,240,0.6));
            border-top-left-radius: 15px; border-top-right-radius: 15px;
        """)
        tb = QHBoxLayout(self.title_bar_widget)
        tb.setContentsMargins(18, 0, 18, 0)

        self.title_label = QLabel(f"Excel 多副表智能整合系统  v{__version__}")
        self.title_label.setStyleSheet(
            "font-size:14px;font-weight:bold;color:#1C1C1E;"
            "font-family:'Microsoft YaHei';background:transparent;")
        tb.addWidget(self.title_label)
        tb.addStretch()

        close_btn = QPushButton("×")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton{background:#FF5F56;color:white;font-size:14px;
                font-weight:bold;border:none;border-radius:12px;}
            QPushButton:hover{background:#E0483F;}
        """)
        close_btn.clicked.connect(self.close)
        tb.addWidget(close_btn)
        self.layout.addWidget(self.title_bar_widget)

    def create_merge_group(self):
        self.merge_group = QGroupBox()
        self.merge_group.setStyleSheet(
            "QGroupBox{border:none;background:transparent;margin:0;padding:0;}")
        gml = QVBoxLayout(self.merge_group)
        gml.setContentsMargins(0, 0, 0, 0)
        gml.setSpacing(10)

        lbl = QLabel("待合并 Excel 文件列表")
        lbl.setStyleSheet(
            "font-family:'Microsoft YaHei';font-size:13px;"
            "font-weight:bold;color:#1C1C1E;background:transparent;")
        gml.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(15)

        self.merge_file_list = QListWidget()
        self.merge_file_list.setStyleSheet("""
            QListWidget{background:rgba(255,255,255,0.55);color:#2C2C2E;
                border:none;border-radius:8px;font-family:'Microsoft YaHei';
                font-size:12px;padding:5px;}
            QListWidget::item{padding:6px;border:none;background:transparent;}
            QListWidget::item:selected{background:rgba(16,124,65,0.85);
                color:white;border-radius:5px;}
        """)
        self.merge_file_list.setMinimumHeight(160)
        self.merge_file_list.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.merge_file_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection)
        self.merge_file_list.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu)
        self.merge_file_list.customContextMenuRequested.connect(
            self._on_file_list_context_menu)

        # Delete 键直接删除选中文件
        from PyQt6.QtGui import QKeySequence, QShortcut
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.merge_file_list,
                  self.remove_selected_file)

        self.merge_file_container = DragDropWidget(
            self.merge_file_list, None, self.merge_files,
            self.update_file_count_label)
        row.addWidget(self.merge_file_container, stretch=3)

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(10)
        for label, slot, color, hover in [
            ("➕ 浏览选择", self.select_files,       "rgba(0,122,255,0.9)", "#0051A8"),
            ("➖ 移除选中", self.remove_selected_file, "rgba(255,149,0,0.9)", "#D67D00"),
            ("🗑️ 清空列表", self.clear_all_files,     "rgba(255,59,48,0.9)",  "#C62820"),
        ]:
            btn = QPushButton(label)
            btn.setStyleSheet(self.get_btn_style(color, hover))
            btn.clicked.connect(slot)
            btn_layout.addWidget(btn)
        row.addLayout(btn_layout, stretch=1)
        gml.addLayout(row)
        self.layout.addWidget(self.merge_group)

    def create_options_group(self):
        self.options_container = QWidget()
        self.options_container.setStyleSheet("""
            QWidget{background-color:rgba(240,240,245,0.4);border-radius:8px;}
        """)
        ol = QHBoxLayout(self.options_container)
        ol.setContentsMargins(15, 8, 15, 8)

        checkbox_qss = """
            QCheckBox {
                font-family: 'Microsoft YaHei';
                font-size: 12px;
                color: #2C2C2E;
                background: transparent;
            }
        """ + _indicator_stylesheet()
        self.chk_source = QCheckBox(" 追加「来源文件」和「来源副表」信息列")
        self.chk_source.setChecked(True)
        self.chk_source.setStyleSheet(checkbox_qss)

        self.chk_autofit = QCheckBox(" 导出时自动智能优化列宽")
        self.chk_autofit.setChecked(True)
        self.chk_autofit.setStyleSheet(checkbox_qss)

        ol.addWidget(self.chk_source)
        ol.addWidget(self.chk_autofit)
        self.layout.addWidget(self.options_container)

        self.btn_merge = QPushButton("⚡ 预览选列 · 开始整合")
        self.btn_merge.setFixedHeight(42)
        self.btn_merge.setStyleSheet("""
            QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 #34C759,stop:1 #28A745);color:white;border-radius:8px;
                font-family:'Microsoft YaHei';font-size:13px;font-weight:bold;border:none;}
            QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 #28A745,stop:1 #1E7E34);}
        """)
        self.btn_merge.clicked.connect(self.perform_excel_merge)
        self.layout.addWidget(self.btn_merge)

    def create_log_group(self):
        self.log_group = QGroupBox()
        self.log_group.setStyleSheet(
            "QGroupBox{border:none;background:transparent;margin:0;padding:0;}")
        ll = QVBoxLayout(self.log_group)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(8)

        lbl = QLabel("动态运行日志")
        lbl.setStyleSheet(
            "font-family:'Microsoft YaHei';font-size:13px;"
            "font-weight:bold;color:#1C1C1E;background:transparent;")
        ll.addWidget(lbl)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit{background-color:rgba(30,30,35,0.05);color:#2C2C2E;
                border:none;border-radius:8px;
                font-family:'Consolas','Microsoft YaHei';
                font-size:12px;padding:8px;}
        """)
        self.log_text.setMinimumHeight(120)
        ll.addWidget(self.log_text)

        # 合并完成卡片：预先创建，默认隐藏，不动态插入避免布局跳动
        self._merge_done_card = QWidget()
        self._merge_done_card.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 rgba(52,199,89,0.18), stop:1 rgba(40,167,69,0.12));
                border: 1px solid rgba(52,199,89,0.45);
                border-radius: 8px;
            }
        """)
        card_row = QHBoxLayout(self._merge_done_card)
        card_row.setContentsMargins(12, 10, 12, 10)
        card_row.setSpacing(10)
        self._card_msg = QLabel("")
        self._card_msg.setStyleSheet(
            "font-family:'Microsoft YaHei';font-size:12px;font-weight:bold;"
            "color:#1B5E20;background:transparent;border:none;")
        card_row.addWidget(self._card_msg, stretch=1)
        self._btn_open_file   = QPushButton("📂  打开文件")
        self._btn_open_folder = QPushButton("🔍  打开所在文件夹")
        card_btn_style = """
            QPushButton {
                background: rgba(255,255,255,0.85);
                color: #1B5E20;
                border: 1px solid rgba(52,199,89,0.5);
                border-radius: 6px;
                font-family: 'Microsoft YaHei';
                font-size: 11px;
                font-weight: bold;
                padding: 6px 12px;
            }
            QPushButton:hover { background: #FFFFFF; }
        """
        self._btn_open_file.setStyleSheet(card_btn_style)
        self._btn_open_folder.setStyleSheet(card_btn_style)
        card_row.addWidget(self._btn_open_file)
        card_row.addWidget(self._btn_open_folder)
        ll.addWidget(self._merge_done_card)
        self._merge_done_card.hide()

        self.layout.addWidget(self.log_group)

        self.merge_file_container.log_text = self.log_text
        self.log_text.append("✨ 系统就绪。支持点击「浏览选择」或直接拖入 Excel 文件。")
        self.log_text.append("   点击「预览选列 · 开始整合」可选择副表、列，并配置去重与多条件排序。")

    def get_btn_style(self, normal, hover):
        return f"""
            QPushButton{{background-color:{normal};color:white;border-radius:6px;
                font-family:'Microsoft YaHei';font-size:12px;font-weight:bold;
                border:none;height:28px;}}
            QPushButton:hover{{background-color:{hover};}}
        """

    # ── 鼠标拖动 ──────────────────────────────────────────────────────
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and e.position().y() <= 45:
            self.dragging      = True
            self.drag_position = e.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, e):
        if self.dragging:
            self.move(e.globalPosition().toPoint() - self.drag_position)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.dragging = False

    # ── 交互逻辑 ──────────────────────────────────────────────────────
    def update_file_count_label(self):
        self.title_label.setText(
            f"Excel 多副表智能整合系统  (已导入 {len(self.merge_files)} 个文件)")

    def select_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择待合并的 Excel 文件", "", "Excel 文件 (*.xlsx *.xls)")
        for f in files:
            if f not in self.merge_files:
                self.merge_files.append(f)
                self.merge_file_list.addItem(f"📄  {os.path.basename(f)}")
                self.log_text.append(f"【手动添加】{f}")
        if files:
            self.update_file_count_label()

    def remove_selected_file(self):
        """修复：收集所有选中行后倒序删除，避免索引偏移"""
        rows = sorted(
            set(self.merge_file_list.row(it)
                for it in self.merge_file_list.selectedItems()),
            reverse=True)
        for row in rows:
            self.merge_file_list.takeItem(row)
            del self.merge_files[row]
        if rows:
            self.log_text.append("【配置变更】已移除选中文件。")
            self.update_file_count_label()

    def clear_all_files(self):
        self.merge_files.clear()
        self.merge_file_list.clear()
        self.log_text.append("【配置变更】文件列表已清空。")
        self.update_file_count_label()

    def _on_file_list_context_menu(self, pos):
        item = self.merge_file_list.itemAt(pos)
        if item is None:
            return
        self.merge_file_list.setCurrentItem(item)   # 右键时高亮对应行
        row = self.merge_file_list.row(item)
        if row < 0 or row >= len(self.merge_files):
            return
        path = self.merge_files[row]

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: #FFFFFF;
                border: 1px solid #C8C8CC;
                border-radius: 6px;
                font-family: 'Microsoft YaHei';
                font-size: 12px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px;
                border-radius: 4px;
            }
            QMenu::item:selected { background: #E5F0FF; color: #0071E3; }
        """)
        act_remove = menu.addAction("移除此文件")
        act_folder = menu.addAction("打开所在文件夹")
        menu.addSeparator()
        act_front = menu.addAction("移到最前")
        act_back  = menu.addAction("移到最后")

        action = menu.exec(self.merge_file_list.mapToGlobal(pos))
        if action == act_remove:
            self.merge_file_list.takeItem(row)
            del self.merge_files[row]
            self.log_text.append(f"【配置变更】已移除：{os.path.basename(path)}")
            self.update_file_count_label()
        elif action == act_folder:
            folder = os.path.dirname(path)
            if os.path.isdir(folder):
                open_path(folder)
        elif action == act_front and row > 0:
            self.merge_files.insert(0, self.merge_files.pop(row))
            self._rebuild_file_list_ui()
            self.log_text.append(f"【顺序调整】{os.path.basename(path)} 已移到最前")
        elif action == act_back and row < len(self.merge_files) - 1:
            self.merge_files.append(self.merge_files.pop(row))
            self._rebuild_file_list_ui()
            self.log_text.append(f"【顺序调整】{os.path.basename(path)} 已移到最后")

    def _rebuild_file_list_ui(self):
        self.merge_file_list.clear()
        for path in self.merge_files:
            self.merge_file_list.addItem(f"📄  {os.path.basename(path)}")

    def _hide_merge_done_card(self):
        self._merge_done_card.hide()

    def _show_merge_done_card(self, save_path):
        self._card_msg.setText(f"🎉  合并完成 · {os.path.basename(save_path)}")
        # 重新绑定按钮（每次合并路径不同）
        try:
            self._btn_open_file.clicked.disconnect()
            self._btn_open_folder.clicked.disconnect()
        except Exception:
            pass
        self._btn_open_file.clicked.connect(lambda: open_path(save_path))
        self._btn_open_folder.clicked.connect(lambda: reveal_in_explorer(save_path))
        self._merge_done_card.show()

    # ── 核心合并 ──────────────────────────────────────────────────────
    def perform_excel_merge(self):
        if not self.merge_files:
            QMessageBox.warning(self, "警告", "请先添加需要合并的 Excel 文件！")
            return

        dialog = PreviewDialog(self.merge_files, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        selections = dialog.get_selections()
        dedupe_col = dialog.get_dedupe_col()
        sort_rules = dialog.get_sort_rules()

        if not selections:
            QMessageBox.warning(self, "警告", "没有选中任何副表或列，请检查配置。")
            return

        save_path, selected_filter = QFileDialog.getSaveFileName(
            self, "选择保存路径", "", "Excel 工作簿 (*.xlsx);;PNG 图片 (*.png)")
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

        if self._worker and self._worker.isRunning():
            QMessageBox.information(self, "提示", "正在合并中，请稍候完成后再试。")
            return

        # 禁用按钮，防止重复点击
        self.btn_merge.setEnabled(False)
        self.btn_merge.setText("⏳ 合并中，请稍候...")

        self.log_text.append("─" * 50)
        self.log_text.append("⏳ 开始合并，后台处理中，界面保持响应...")
        self._hide_merge_done_card()

        self._worker = MergeWorker(
            selections, dedupe_col, sort_rules, save_path,
            output_format,
            self.chk_source.isChecked(),
            self.chk_autofit.isChecked()
        )
        self._worker.log.connect(self.log_text.append)
        self._worker.done.connect(self._on_merge_done)
        self._worker.error.connect(self._on_merge_error)
        self._worker.start()

    def _on_merge_done(self, save_path, rows, cols):
        self.log_text.append("─" * 50)
        self.log_text.append(f"🎉 合并完成！共 {rows} 行 · {cols} 列")
        self.log_text.append(f"💾 已保存至：{save_path}")
        self.log_text.append("─" * 50)
        self._show_merge_done_card(save_path)
        self.btn_merge.setEnabled(True)
        self.btn_merge.setText("⚡ 预览选列 · 开始整合")
        self._worker.deleteLater()
        self._worker = None

    def _on_merge_error(self, msg):
        self.log_text.append(f"❌ 错误：{msg}")
        QMessageBox.critical(self, "运行错误", f"发生错误：\n{msg}")
        self.btn_merge.setEnabled(True)
        self.btn_merge.setText("⚡ 预览选列 · 开始整合")
        self._worker.deleteLater()
        self._worker = None

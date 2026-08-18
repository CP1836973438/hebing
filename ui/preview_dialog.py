import os

import pandas as pd
from PyQt6.QtCore import Qt, QPoint, QSize
from PyQt6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDialog, QFrame, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QSplitter, QTableWidget, QTableWidgetItem, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.sorting import (
    MAX_SORT_RULES, SORT_MODE_BY_LABEL, SORT_MODE_LABELS, apply_sort_to_dataframe,
)
from ui.styles import _indicator_stylesheet, style_combo_popup
from ui.widgets import SortRuleRow


class PreviewDialog(QDialog):
    """
    左侧：文件树（副表勾选）
    右上：列勾选列表
    右下：数据预览表格
    底部：去重配置 + 确认/取消
    """
    STYLE = """
        QDialog {
            background-color: #F5F5F7;
            border-radius: 12px;
            border: 1px solid #C8C8CC;
        }
        QLabel#section {
            font-family: 'Microsoft YaHei';
            font-size: 12px;
            font-weight: bold;
            color: #1C1C1E;
            background: transparent;
        }
        QTreeWidget, QListWidget, QTableWidget {
            background: #FFFFFF;
            border: 1px solid #C8C8CC;
            border-radius: 6px;
            font-family: 'Microsoft YaHei';
            font-size: 11px;
            color: #1C1C1E;
        }
        QTreeWidget::item {
            padding: 5px 10px 5px 6px;
            min-height: 26px;
            color: #1C1C1E;
        }
        QListWidget::item {
            padding: 5px 12px 5px 8px;
            min-height: 26px;
            color: #1C1C1E;
        }
        QTreeWidget::item:hover, QListWidget::item:hover {
            background: #F2F2F7;
        }
        QTreeWidget::item:selected, QListWidget::item:selected {
            background: #E8F0FE;
            color: #1C1C1E;
            border-radius: 4px;
        }
        QTreeWidget::item:selected:hover, QListWidget::item:selected:hover {
            background: #D6E4FF;
            color: #1C1C1E;
        }
        QListWidget QCheckBox {
            background: transparent;
            padding: 2px 4px;
        }
    """ + _indicator_stylesheet() + """
        QHeaderView::section {
            background: #E5E5EA;
            border: none;
            border-bottom: 1px solid #C8C8CC;
            padding: 4px 8px;
            font-family: 'Microsoft YaHei';
            font-size: 11px;
            font-weight: bold;
            color: #1C1C1E;
        }
        QTableWidget {
            gridline-color: #E5E5EA;
        }
        QPushButton#action {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #34C759,stop:1 #28A745);
            color: white;
            border: none;
            border-radius: 7px;
            font-family: 'Microsoft YaHei';
            font-size: 12px;
            font-weight: bold;
            padding: 8px 24px;
        }
        QPushButton#action:hover { background: #248A3D; }
        QPushButton#cancel {
            background: #E5E5EA;
            color: #1C1C1E;
            border: 1px solid #C8C8CC;
            border-radius: 7px;
            font-family: 'Microsoft YaHei';
            font-size: 12px;
            padding: 8px 20px;
        }
        QPushButton#cancel:hover { background: #D1D1D6; }
        QPushButton#small {
            background: #E5F0FF;
            color: #0071E3;
            border: 1px solid #B8D4FF;
            border-radius: 5px;
            font-family: 'Microsoft YaHei';
            font-size: 11px;
            padding: 3px 10px;
        }
        QPushButton#small:hover { background: #CCE0FF; }
        QComboBox {
            background: #FFFFFF;
            border: 1px solid #C8C8CC;
            border-radius: 5px;
            font-family: 'Microsoft YaHei';
            font-size: 11px;
            color: #1C1C1E;
            padding: 3px 8px;
        }
        QComboBox:disabled {
            background: #F0F0F2;
            color: #8E8E93;
        }
        QComboBox::drop-down {
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 22px;
            border-left: 1px solid #C8C8CC;
            border-top-right-radius: 5px;
            border-bottom-right-radius: 5px;
            background: #F5F5F7;
        }
        QComboBox::down-arrow {
            width: 0;
            height: 0;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 5px solid #636366;
            margin-right: 6px;
        }
        QComboBox QAbstractItemView {
            background-color: #FFFFFF;
            color: #1C1C1E;
            border: 1px solid #C8C8CC;
            border-radius: 4px;
            padding: 2px;
            outline: 0;
            selection-background-color: #0071E3;
            selection-color: #FFFFFF;
        }
        QComboBox QAbstractItemView::item {
            min-height: 24px;
            padding: 2px 8px;
        }
        QComboBox QAbstractItemView::item:hover {
            background-color: #E5F0FF;
            color: #0071E3;
        }
        QComboBox QAbstractItemView::item:selected {
            background-color: #0071E3;
            color: #FFFFFF;
        }
        QCheckBox {
            font-family: 'Microsoft YaHei';
            font-size: 12px;
            color: #1C1C1E;
            background: transparent;
        }
        QFrame#divider {
            background: #C8C8CC;
            max-height: 1px;
        }
        QScrollBar:vertical {
            background: #F5F5F7;
            width: 8px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical {
            background: #C8C8CC;
            border-radius: 4px;
            min-height: 20px;
        }
        QScrollBar::handle:vertical:hover { background: #AEAEB2; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
    """

    def __init__(self, file_paths, parent=None):
        super().__init__(parent)
        self.setWindowTitle("预览配置 — 选择副表与列")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.resize(980, 720)
        self.setStyleSheet(self.STYLE)

        # 预览阶段：只读表头 + 前5行，不加载完整数据
        # file_data: {path: {sheet_name: df}}  df 最多6行（含表头）
        self.file_data = {}
        for path in file_paths:
            try:
                xl = pd.ExcelFile(path)
                cleaned = {}
                for sname in xl.sheet_names:
                    # nrows=5 只读5行数据，获取列名和预览足够
                    df = pd.read_excel(xl, sheet_name=sname, dtype=str, nrows=5)
                    df.columns = [str(c).strip() for c in df.columns]
                    df = df.dropna(how='all')
                    cleaned[sname] = df
                self.file_data[path] = cleaned
            except Exception as e:
                self.file_data[path] = {"__ERROR__": str(e)}

        # 选择状态
        # sheet_sel: {(path, sheet): bool}
        # col_sel:   {(path, sheet): set of col names}
        self.sheet_sel = {}
        self.col_sel   = {}
        for path, sheets in self.file_data.items():
            for sname, df in sheets.items():
                if sname == "__ERROR__" or not hasattr(df, "columns"):
                    continue
                self.sheet_sel[(path, sname)] = True
                self.col_sel[(path, sname)]   = set(df.columns)

        self.current_key = None   # (path, sheet) currently shown on right
        self._building   = False  # guard against recursive signals

        self._build_ui()
        self._populate_tree()
        self._refresh_common_cols()
        self._refresh_output_columns()
        # select first sheet
        self.tree.expandAll()
        first = self.tree.topLevelItem(0)
        if first and first.childCount():
            self.tree.setCurrentItem(first.child(0))

    # ── UI build ──────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # title bar
        title_bar = QWidget()
        title_bar.setFixedHeight(44)
        title_bar.setStyleSheet("""
            background: #E8E8ED;
            border-top-left-radius: 12px;
            border-top-right-radius: 12px;
            border-bottom: 1px solid #C8C8CC;
        """)
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(18, 0, 14, 0)
        lbl = QLabel("📋  预览配置 — 选择副表与列")
        lbl.setStyleSheet("font-family:'Microsoft YaHei';font-size:13px;font-weight:bold;color:#1C1C1E;background:transparent;")
        tb_layout.addWidget(lbl)
        tb_layout.addStretch()
        close_btn = QPushButton("×")
        close_btn.setFixedSize(22, 22)
        close_btn.setStyleSheet("QPushButton{background:#FF5F56;color:white;border:none;border-radius:11px;font-size:13px;font-weight:bold;}QPushButton:hover{background:#E0483F;}")
        close_btn.clicked.connect(self.reject)
        tb_layout.addWidget(close_btn)
        root.addWidget(title_bar)

        # drag support for title bar
        self._drag = False
        self._drag_pos = QPoint()
        title_bar.mousePressEvent   = self._tb_press
        title_bar.mouseMoveEvent    = self._tb_move
        title_bar.mouseReleaseEvent = lambda e: setattr(self, '_drag', False)

        # body
        body = QWidget()
        body.setStyleSheet("background: #F5F5F7;")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(16, 12, 16, 14)
        body_layout.setSpacing(10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("QSplitter::handle{background:#C8C8CC;width:1px;}")

        # ── Left: file tree ──
        left = QWidget()
        left.setStyleSheet("background:#F5F5F7;")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 6, 0)
        left_layout.setSpacing(6)

        file_header = QHBoxLayout()
        lbl_left = QLabel("文件 / 副表")
        lbl_left.setObjectName("section")
        file_header.addWidget(lbl_left)
        file_header.addStretch()
        btn_sheets_all = QPushButton("全选")
        btn_sheets_all.setObjectName("small")
        btn_sheets_all.clicked.connect(self._select_all_sheets)
        btn_sheets_none = QPushButton("清空")
        btn_sheets_none.setObjectName("small")
        btn_sheets_none.clicked.connect(self._clear_all_sheets)
        file_header.addWidget(btn_sheets_all)
        file_header.addWidget(btn_sheets_none)
        left_layout.addLayout(file_header)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setColumnCount(1)
        self.tree.setIndentation(24)
        self.tree.setUniformRowHeights(True)
        self.tree.setAnimated(False)
        self.tree.itemChanged.connect(self._on_tree_item_changed)
        self.tree.currentItemChanged.connect(self._on_tree_selection)
        left_layout.addWidget(self.tree, stretch=1)

        self.common_cols_group = QGroupBox("共有列")
        self.common_cols_group.setCheckable(True)
        self.common_cols_group.setChecked(True)
        self.common_cols_group.setStyleSheet("""
            QGroupBox {
                font-family: 'Microsoft YaHei';
                font-size: 12px;
                font-weight: bold;
                color: #1C1C1E;
                border: 1px solid #C8C8CC;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 18px;
                background: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }
        """)
        common_layout = QVBoxLayout(self.common_cols_group)
        common_layout.setContentsMargins(8, 4, 8, 8)
        common_layout.setSpacing(6)
        self.common_cols_list = QListWidget()
        self.common_cols_list.setMaximumHeight(120)
        self.common_cols_list.setSpacing(2)
        common_layout.addWidget(self.common_cols_list)
        self.btn_apply_common = QPushButton("应用到所有副表")
        self.btn_apply_common.setObjectName("small")
        self.btn_apply_common.clicked.connect(self._apply_common_cols)
        common_layout.addWidget(self.btn_apply_common)
        # 折叠/展开内容区（勾选标题旁的复选框）
        self.common_cols_group.toggled.connect(self._on_common_group_toggled)
        left_layout.addWidget(self.common_cols_group)

        left.setMinimumWidth(220)
        splitter.addWidget(left)

        # ── Right ──
        right = QWidget()
        right.setStyleSheet("background:#F5F5F7;")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(6, 0, 0, 0)
        right_layout.setSpacing(8)

        # columns section
        col_header = QHBoxLayout()
        lbl_col = QLabel("列选择")
        lbl_col.setObjectName("section")
        col_header.addWidget(lbl_col)
        col_header.addStretch()
        btn_all  = QPushButton("全选")
        btn_all.setObjectName("small")
        btn_all.clicked.connect(self._select_all_cols)
        btn_none = QPushButton("全不选")
        btn_none.setObjectName("small")
        btn_none.clicked.connect(self._deselect_all_cols)
        col_header.addWidget(btn_all)
        col_header.addWidget(btn_none)
        right_layout.addLayout(col_header)

        self.col_list = QListWidget()
        self.col_list.setFixedHeight(160)
        self.col_list.setSpacing(2)
        right_layout.addWidget(self.col_list)

        # divider
        div = QFrame()
        div.setObjectName("divider")
        div.setFrameShape(QFrame.Shape.HLine)
        right_layout.addWidget(div)

        # preview section
        lbl_prev = QLabel("数据预览（前 5 行）")
        lbl_prev.setObjectName("section")
        right_layout.addWidget(lbl_prev)

        self.preview_table = QTableWidget()
        self.preview_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.preview_table.verticalHeader().setVisible(False)
        right_layout.addWidget(self.preview_table)

        splitter.addWidget(right)
        splitter.setSizes([240, 720])
        body_layout.addWidget(splitter, stretch=1)

        # ── Dedupe bar ──
        div2 = QFrame()
        div2.setObjectName("divider")
        div2.setFrameShape(QFrame.Shape.HLine)
        body_layout.addWidget(div2)

        dedupe_row = QHBoxLayout()
        dedupe_row.setSpacing(10)
        self.chk_dedupe = QCheckBox("合并后去重，依据列：")
        self.chk_dedupe.stateChanged.connect(self._on_dedupe_toggle)
        dedupe_row.addWidget(self.chk_dedupe)
        self.combo_dedupe = QComboBox()
        self.combo_dedupe.setMinimumWidth(180)
        self.combo_dedupe.setEnabled(False)
        style_combo_popup(self.combo_dedupe)
        dedupe_row.addWidget(self.combo_dedupe)
        dedupe_row.addStretch()
        body_layout.addLayout(dedupe_row)

        # ── Sort bar ──
        sort_header = QHBoxLayout()
        sort_header.setSpacing(10)
        self.chk_sort = QCheckBox("合并后多条件排序")
        self.chk_sort.stateChanged.connect(self._on_sort_toggle)
        sort_header.addWidget(self.chk_sort)
        sort_header.addWidget(QLabel("主列排序模式："))
        self.combo_sort_mode = QComboBox()
        self.combo_sort_mode.setMinimumWidth(88)
        for _, label in SORT_MODE_LABELS:
            self.combo_sort_mode.addItem(label)
        self.combo_sort_mode.setCurrentIndex(1)   # 默认自然排序
        self.combo_sort_mode.setEnabled(False)
        self.combo_sort_mode.currentIndexChanged.connect(self._on_sort_rule_changed)
        style_combo_popup(self.combo_sort_mode)
        sort_header.addWidget(self.combo_sort_mode)
        self.btn_add_sort = QPushButton("添加条件")
        self.btn_add_sort.setObjectName("small")
        self.btn_add_sort.setEnabled(False)
        self.btn_add_sort.clicked.connect(self._add_sort_rule)
        sort_header.addWidget(self.btn_add_sort)
        sort_header.addStretch()
        body_layout.addLayout(sort_header)

        sort_hint = QLabel(
            "条件 1 为主排序列，使用上方模式；条件 2 及以后自动识别列类型（如 U 位→数值）。"
            " 模式：文本=字典序 | 自然=机柜编码（A→B→AA）| 数值 | 日期")
        sort_hint.setStyleSheet(
            "font-family:'Microsoft YaHei';font-size:10px;color:#8E8E93;background:transparent;")
        sort_hint.setWordWrap(True)
        body_layout.addWidget(sort_hint)

        self.sort_rules_host = QWidget()
        self.sort_rules_layout = QVBoxLayout(self.sort_rules_host)
        self.sort_rules_layout.setContentsMargins(0, 0, 0, 0)
        self.sort_rules_layout.setSpacing(6)
        body_layout.addWidget(self.sort_rules_host)

        self.sort_rule_rows = []
        self._add_sort_rule(initial=True)

        # ── Bottom buttons ──
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        confirm_btn = QPushButton("确认并合并")
        confirm_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #34C759,stop:1 #28A745);
                color: white;
                border: none;
                border-radius: 7px;
                font-family: 'Microsoft YaHei';
                font-size: 12px;
                font-weight: bold;
                padding: 8px 24px;
            }
            QPushButton:hover { background: #248A3D; }
            QPushButton:pressed { background: #1E7A35; }
        """)
        confirm_btn.clicked.connect(self.accept)
        btn_row.addWidget(confirm_btn)
        body_layout.addLayout(btn_row)

        root.addWidget(body)

    def _on_common_group_toggled(self, checked):
        self.common_cols_list.setVisible(checked)
        self.btn_apply_common.setVisible(checked)

    def _tb_press(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag = True
            self._drag_pos = e.globalPosition().toPoint() - self.pos()
    def _tb_move(self, e):
        if self._drag:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

    # ── Tree population ────────────────────────────────────────────────
    def _populate_tree(self):
        self._building = True
        self.tree.clear()
        for path, sheets in self.file_data.items():
            fname = os.path.basename(path)

            # 读取失败的文件
            if "__ERROR__" in sheets:
                err_msg = sheets["__ERROR__"]
                file_item = QTreeWidgetItem([f"❌  [读取失败]  {fname}"])
                file_item.setData(0, Qt.ItemDataRole.UserRole, ('file', path))
                file_item.setToolTip(0, f"读取失败：{err_msg}")
                file_item.setForeground(0, __import__('PyQt6.QtGui', fromlist=['QColor']).QColor('#FF3B30'))
                file_item.setFlags(file_item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
                self.tree.addTopLevelItem(file_item)
                continue

            file_item = QTreeWidgetItem([f"   📊  {fname}"])
            file_item.setData(0, Qt.ItemDataRole.UserRole, ('file', path))
            file_item.setFlags(file_item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
            all_checked = all(self.sheet_sel.get((path, s), True) for s in sheets)
            file_item.setCheckState(0, Qt.CheckState.Checked if all_checked else Qt.CheckState.PartiallyChecked)
            for sname, df in sheets.items():
                ncols = df.shape[1]
                sheet_item = QTreeWidgetItem([f"      📋  {sname}  ({ncols} 列)"])
                sheet_item.setData(0, Qt.ItemDataRole.UserRole, ('sheet', path, sname))
                sheet_item.setFlags(sheet_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                sel = self.sheet_sel.get((path, sname), True)
                sheet_item.setCheckState(0, Qt.CheckState.Checked if sel else Qt.CheckState.Unchecked)
                file_item.addChild(sheet_item)
            self.tree.addTopLevelItem(file_item)
        self._building = False

    def _on_tree_item_changed(self, item, col):
        if self._building:
            return
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        self.tree.blockSignals(True)
        try:
            checked = item.checkState(0) == Qt.CheckState.Checked
            if data[0] == 'sheet':
                _, path, sname = data
                self.sheet_sel[(path, sname)] = checked
        finally:
            self.tree.blockSignals(False)
        self._refresh_common_cols()
        self._refresh_output_columns()

    def _on_tree_selection(self, current, _prev):
        if not current:
            return
        data = current.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        if data[0] == 'sheet':
            _, path, sname = data
            self._show_sheet(path, sname)

    # ── 列勾选列表（QCheckBox 控件，避免 indicator 压字）────────────────
    def _add_checkbox_list_row(self, list_widget, name, checked, on_change=None):
        item = QListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, name)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        item.setSizeHint(QSize(0, 30))
        cb = QCheckBox(name)
        cb.setChecked(checked)
        cb.setCursor(Qt.CursorShape.PointingHandCursor)
        if on_change:
            cb.stateChanged.connect(lambda _s: on_change())
        list_widget.addItem(item)
        list_widget.setItemWidget(item, cb)
        return cb

    def _checkbox_list_checked(self, list_widget):
        selected = set()
        for i in range(list_widget.count()):
            item = list_widget.item(i)
            w = list_widget.itemWidget(item)
            if w and isinstance(w, QCheckBox) and w.isChecked():
                selected.add(item.data(Qt.ItemDataRole.UserRole))
        return selected

    def _set_checkbox_list_all(self, list_widget, checked):
        for i in range(list_widget.count()):
            w = list_widget.itemWidget(list_widget.item(i))
            if isinstance(w, QCheckBox):
                w.setChecked(checked)

    def _on_col_list_changed(self):
        if self._building or not self.current_key:
            return
        path, sname = self.current_key
        sel = self._checkbox_list_checked(self.col_list)
        self.col_sel[(path, sname)] = sel
        df = self.file_data[path].get(sname)
        if df is not None:
            self._refresh_preview(df, sel)
        self._refresh_output_columns()

    # ── Column list ────────────────────────────────────────────────────
    def _show_sheet(self, path, sname):
        self.current_key = (path, sname)
        df = self.file_data[path].get(sname)
        if df is None:
            return
        selected_cols = self.col_sel.get((path, sname), set(df.columns))

        self._building = True
        self.col_list.clear()
        for col in df.columns:
            self._add_checkbox_list_row(
                self.col_list, col, col in selected_cols, self._on_col_list_changed)
        self._building = False

        self._refresh_preview(df, selected_cols)

    def _select_all_sheets(self):
        for key in self.sheet_sel:
            self.sheet_sel[key] = True
        self._sync_tree_checks()
        self._refresh_common_cols()
        self._refresh_output_columns()

    def _clear_all_sheets(self):
        for key in self.sheet_sel:
            self.sheet_sel[key] = False
        self._sync_tree_checks()
        self._refresh_common_cols()
        self._refresh_output_columns()

    def _sync_tree_checks(self):
        self._building = True
        for fi in range(self.tree.topLevelItemCount()):
            file_item = self.tree.topLevelItem(fi)
            data = file_item.data(0, Qt.ItemDataRole.UserRole)
            if not data or data[0] != 'file':
                continue
            path = data[1]
            all_checked = True
            any_checked = False
            for ci in range(file_item.childCount()):
                child = file_item.child(ci)
                cdata = child.data(0, Qt.ItemDataRole.UserRole)
                if cdata and cdata[0] == 'sheet':
                    _, _, sname = cdata
                    sel = self.sheet_sel.get((path, sname), True)
                    child.setCheckState(
                        0, Qt.CheckState.Checked if sel else Qt.CheckState.Unchecked)
                    all_checked = all_checked and sel
                    any_checked = any_checked or sel
            if any_checked and not all_checked:
                file_item.setCheckState(0, Qt.CheckState.PartiallyChecked)
            elif any_checked:
                file_item.setCheckState(0, Qt.CheckState.Checked)
            else:
                file_item.setCheckState(0, Qt.CheckState.Unchecked)
        self._building = False

    def _checked_sheet_keys(self):
        return [
            (path, sname)
            for path, sheets in self.file_data.items()
            for sname, df in sheets.items()
            if sname != "__ERROR__"
            and hasattr(df, "columns")
            if self.sheet_sel.get((path, sname), True)
        ]

    def _compute_common_column_names(self):
        keys = self._checked_sheet_keys()
        if not keys:
            return []
        common = None
        for path, sname in keys:
            df = self.file_data[path].get(sname)
            if df is None:
                continue
            cols = set(df.columns)
            common = cols if common is None else common & cols
        if common is None:
            return []
        first_path, first_sname = keys[0]
        order = list(self.file_data[first_path][first_sname].columns)
        return [c for c in order if c in common]

    def _refresh_common_cols(self):
        cols = self._compute_common_column_names()
        prev_checked = self._checkbox_list_checked(self.common_cols_list)
        self._building = True
        self.common_cols_list.clear()
        for col in cols:
            checked = col in prev_checked if prev_checked else True
            self._add_checkbox_list_row(self.common_cols_list, col, checked)
        self._building = False

    def _apply_common_cols(self):
        selected = self._checkbox_list_checked(self.common_cols_list)
        if not selected:
            QMessageBox.information(self, "提示", "请先在共有列中勾选要保留的列。")
            return
        for path, sname in self._checked_sheet_keys():
            df = self.file_data[path].get(sname)
            if df is None:
                continue
            self.col_sel[(path, sname)] = {c for c in df.columns if c in selected}
        if self.current_key:
            path, sname = self.current_key
            self._show_sheet(path, sname)
        self._refresh_output_columns()

    def _select_all_cols(self):
        self._building = True
        self._set_checkbox_list_all(self.col_list, True)
        self._building = False
        if self.current_key:
            path, sname = self.current_key
            df = self.file_data[path][sname]
            self.col_sel[(path, sname)] = set(df.columns)
            self._refresh_preview(df, self.col_sel[(path, sname)])
        self._refresh_output_columns()

    def _deselect_all_cols(self):
        self._building = True
        self._set_checkbox_list_all(self.col_list, False)
        self._building = False
        if self.current_key:
            path, sname = self.current_key
            df = self.file_data[path][sname]
            self.col_sel[(path, sname)] = set()
            self._refresh_preview(df, set())
        self._refresh_output_columns()

    # ── Preview table ──────────────────────────────────────────────────
    def _refresh_preview(self, df, selected_cols):
        ordered = [c for c in df.columns if c in selected_cols]
        preview = df[ordered].copy() if ordered else pd.DataFrame()
        if not preview.empty and self.chk_sort.isChecked():
            rules = self.get_sort_rules()
            if rules:
                preview = apply_sort_to_dataframe(preview, rules)
        preview = preview.head(5)

        self.preview_table.setRowCount(len(preview))
        self.preview_table.setColumnCount(len(preview.columns))
        self.preview_table.setHorizontalHeaderLabels(list(preview.columns))

        for r, row in enumerate(preview.itertuples(index=False)):
            for c, val in enumerate(row):
                v = "" if pd.isna(val) or str(val) == "nan" else str(val)
                cell = QTableWidgetItem(v)
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.preview_table.setItem(r, c, cell)

    # ── Dedupe ─────────────────────────────────────────────────────────
    def _on_dedupe_toggle(self, state):
        self.combo_dedupe.setEnabled(state == Qt.CheckState.Checked.value)

    def _collect_output_columns(self):
        all_cols = []
        seen = set()
        for (path, sname), sel_cols in self.col_sel.items():
            if self.sheet_sel.get((path, sname), True):
                for c in sel_cols:
                    if c not in seen:
                        all_cols.append(c)
                        seen.add(c)
        return all_cols

    def _refresh_output_columns(self):
        all_cols = self._collect_output_columns()

        current = self.combo_dedupe.currentText()
        self.combo_dedupe.clear()
        self.combo_dedupe.addItems(all_cols)
        idx = self.combo_dedupe.findText(current)
        if idx >= 0:
            self.combo_dedupe.setCurrentIndex(idx)

        snapshots = [row.snapshot() for row in self.sort_rule_rows]
        for row, snap in zip(self.sort_rule_rows, snapshots):
            row.set_columns(all_cols, preserve=snap.get("col"))
            row.restore(snap, all_cols)

        self._update_sort_add_button()

    def _on_sort_toggle(self, state):
        enabled = state == Qt.CheckState.Checked.value
        self.btn_add_sort.setEnabled(enabled)
        self.combo_sort_mode.setEnabled(enabled)
        for row in self.sort_rule_rows:
            row.set_enabled_state(enabled)
        self._update_sort_add_button()
        if self.current_key:
            path, sname = self.current_key
            df = self.file_data[path].get(sname)
            if df is not None:
                self._refresh_preview(df, self.col_sel.get((path, sname), set()))

    def _on_sort_rule_changed(self):
        if self.current_key:
            path, sname = self.current_key
            df = self.file_data[path].get(sname)
            if df is not None:
                self._refresh_preview(df, self.col_sel.get((path, sname), set()))

    def _add_sort_rule(self, initial=False):
        if not initial and len(self.sort_rule_rows) >= MAX_SORT_RULES:
            return
        index = len(self.sort_rule_rows) + 1
        row = SortRuleRow(
            index, self._remove_sort_rule, self._on_sort_rule_changed, self.sort_rules_host)
        row.set_columns(self._collect_output_columns())
        row.set_enabled_state(self.chk_sort.isChecked())
        self.sort_rule_rows.append(row)
        self.sort_rules_layout.addWidget(row)
        self._update_sort_add_button()

    def _remove_sort_rule(self, row):
        if len(self.sort_rule_rows) <= 1:
            return
        self.sort_rule_rows.remove(row)
        self.sort_rules_layout.removeWidget(row)
        row.deleteLater()
        for i, r in enumerate(self.sort_rule_rows, start=1):
            r.set_index(i)
        self._update_sort_add_button()
        self._on_sort_rule_changed()

    def _update_sort_add_button(self):
        at_max = len(self.sort_rule_rows) >= MAX_SORT_RULES
        self.btn_add_sort.setEnabled(self.chk_sort.isChecked() and not at_max)

    def get_sort_rules(self):
        """返回 [(column, ascending, mode), ...]；主列用用户模式，次要列 auto 自动识别。"""
        if not self.chk_sort.isChecked():
            return []
        primary_mode = SORT_MODE_BY_LABEL.get(
            self.combo_sort_mode.currentText(), "text")
        rules = []
        for i, row in enumerate(self.sort_rule_rows):
            rule = row.get_rule()
            if not rule:
                continue
            col, asc = rule
            mode = primary_mode if i == 0 else "auto"
            rules.append((col, asc, mode))
        return rules

    # ── Result getters ─────────────────────────────────────────────────
    def get_selections(self):
        """返回 [(path, sheet_name, [col, ...]), ...]"""
        result = []
        for path, sheets in self.file_data.items():
            for sname, df in sheets.items():
                if sname == "__ERROR__" or not hasattr(df, "columns"):
                    continue
                if not self.sheet_sel.get((path, sname), True):
                    continue
                sel_cols = self.col_sel.get((path, sname), set(df.columns))
                ordered  = [c for c in df.columns if c in sel_cols]
                if ordered:
                    result.append((path, sname, ordered))
        return result

    def get_dedupe_col(self):
        if self.chk_dedupe.isChecked():
            return self.combo_dedupe.currentText() or None
        return None


# ── 主窗口 ────────────────────────────────────────────────────────────────

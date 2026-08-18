"""预览配置 ViewModel：副表/列勾选、去重、排序、预览表。"""
from __future__ import annotations

import os

import pandas as pd
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty

from core.sorting import (
    MAX_SORT_RULES,
    SORT_MODE_BY_LABEL,
    SORT_MODE_LABELS,
    apply_sort_to_dataframe,
)
from ui.vm.models import DictListModel


class PreviewVM(QObject):
    accepted = pyqtSignal()
    rejected = pyqtSignal()
    toast = pyqtSignal(str, str)
    titleChanged = pyqtSignal()
    dedupeEnabledChanged = pyqtSignal()
    sortEnabledChanged = pyqtSignal()
    sortModeChanged = pyqtSignal()
    dedupeColChanged = pyqtSignal()
    commonExpandedChanged = pyqtSignal()
    canAddSortChanged = pyqtSignal()
    previewHeadersChanged = pyqtSignal()
    previewRowsChanged = pyqtSignal()
    previewColWidthsChanged = pyqtSignal()
    sortModeLabelsChanged = pyqtSignal()
    outputColumnsChanged = pyqtSignal()
    currentSheetChanged = pyqtSignal()

    def __init__(self, file_paths: list[str], parent=None):
        super().__init__(parent)
        self._file_paths = list(file_paths)
        self._dedupe_enabled = False
        self._sort_enabled = False
        self._sort_mode_label = "自然"
        self._dedupe_col = ""
        self._common_expanded = True
        self._preview_headers: list[str] = []
        self._preview_rows: list[list[str]] = []
        self._preview_col_widths: list[int] = []
        self._output_columns: list[str] = []
        self._sort_mode_labels = [label for _, label in SORT_MODE_LABELS]
        self._building = False
        self._common_dirty = False
        self._export_column_order: list[str] = []
        self._current_key: tuple[str, str] | None = None
        self._selections_cache = None
        self._dedupe_cache = None
        self._sort_rules_cache = None

        self._tree_model = DictListModel(
            ["nodeId", "kind", "path", "sheet", "label", "checked",
             "partial", "expanded", "indent", "error"],
            self,
        )
        self._column_model = DictListModel(["name", "checked"], self)
        self._common_column_model = DictListModel(["name", "checked"], self)
        self._sort_rule_model = DictListModel(
            ["ruleNo", "column", "ascending", "dirLabel"], self)

        self.file_data: dict = {}
        self.sheet_sel: dict[tuple[str, str], bool] = {}
        self.col_sel: dict[tuple[str, str], list] = {}
        self._load_files()
        self._rebuild_tree()
        self._refresh_common_cols()
        self._refresh_output_columns()
        self._ensure_initial_sort_rule()
        self._select_first_sheet()

    @pyqtProperty(QObject, constant=True)
    def treeModel(self):
        return self._tree_model

    @pyqtProperty(QObject, constant=True)
    def columnModel(self):
        return self._column_model

    @pyqtProperty(QObject, constant=True)
    def commonColumnModel(self):
        return self._common_column_model

    @pyqtProperty(QObject, constant=True)
    def sortRuleModel(self):
        return self._sort_rule_model

    @pyqtProperty(bool, notify=dedupeEnabledChanged)
    def dedupeEnabled(self):
        return self._dedupe_enabled

    @dedupeEnabled.setter
    def dedupeEnabled(self, v):
        v = bool(v)
        if self._dedupe_enabled != v:
            self._dedupe_enabled = v
            self.dedupeEnabledChanged.emit()

    @pyqtProperty(bool, notify=sortEnabledChanged)
    def sortEnabled(self):
        return self._sort_enabled

    @sortEnabled.setter
    def sortEnabled(self, v):
        v = bool(v)
        if self._sort_enabled == v:
            return
        self._sort_enabled = v
        self.sortEnabledChanged.emit()
        self.canAddSortChanged.emit()
        self._refresh_current_preview()

    @pyqtProperty(str, notify=sortModeChanged)
    def sortModeLabel(self):
        return self._sort_mode_label

    @sortModeLabel.setter
    def sortModeLabel(self, v):
        if self._sort_mode_label != v:
            self._sort_mode_label = v
            self.sortModeChanged.emit()
            self._refresh_current_preview()

    @pyqtProperty(str, notify=dedupeColChanged)
    def dedupeCol(self):
        return self._dedupe_col

    @dedupeCol.setter
    def dedupeCol(self, v):
        if self._dedupe_col != v:
            self._dedupe_col = v or ""
            self.dedupeColChanged.emit()

    @pyqtProperty(bool, notify=commonExpandedChanged)
    def commonExpanded(self):
        return self._common_expanded

    @commonExpanded.setter
    def commonExpanded(self, v):
        v = bool(v)
        if self._common_expanded != v:
            self._common_expanded = v
            self.commonExpandedChanged.emit()

    @pyqtProperty(bool, notify=canAddSortChanged)
    def canAddSort(self):
        return self._sort_enabled and self._sort_rule_model.rowCount() < MAX_SORT_RULES

    @pyqtProperty("QStringList", notify=previewHeadersChanged)
    def previewHeaders(self):
        return self._preview_headers

    @pyqtProperty("QVariant", notify=previewRowsChanged)
    def previewRows(self):
        return self._preview_rows

    @pyqtProperty("QVariant", notify=previewColWidthsChanged)
    def previewColWidths(self):
        return self._preview_col_widths

    @pyqtProperty("QStringList", notify=sortModeLabelsChanged)
    def sortModeLabels(self):
        return self._sort_mode_labels

    @pyqtProperty("QStringList", notify=outputColumnsChanged)
    def outputColumns(self):
        return self._output_columns

    @pyqtProperty(str, notify=currentSheetChanged)
    def currentPath(self):
        return self._current_key[0] if self._current_key else ""

    @pyqtProperty(str, notify=currentSheetChanged)
    def currentSheet(self):
        return self._current_key[1] if self._current_key else ""

    def _load_files(self):
        for path in self._file_paths:
            try:
                xl = pd.ExcelFile(path)
                cleaned = {}
                for sname in xl.sheet_names:
                    df = pd.read_excel(xl, sheet_name=sname, dtype=str, nrows=5)
                    df.columns = [str(c).strip() for c in df.columns]
                    df = df.dropna(how="all")
                    cleaned[sname] = df
                    self.sheet_sel[(path, sname)] = True
                    self.col_sel[(path, sname)] = list(df.columns)
                self.file_data[path] = cleaned
            except Exception as e:
                self.file_data[path] = {"__ERROR__": str(e)}

    def _rebuild_tree(self):
        rows = []
        for path, sheets in self.file_data.items():
            fname = os.path.basename(path)
            if "__ERROR__" in sheets:
                rows.append({
                    "nodeId": f"err:{path}",
                    "kind": "error",
                    "path": path,
                    "sheet": "",
                    "label": f"[读取失败] {fname}",
                    "checked": False,
                    "partial": False,
                    "expanded": False,
                    "indent": 0,
                    "error": sheets["__ERROR__"],
                })
                continue
            sheet_flags = [self.sheet_sel.get((path, s), True) for s in sheets]
            all_c = all(sheet_flags) if sheet_flags else False
            any_c = any(sheet_flags) if sheet_flags else False
            rows.append({
                "nodeId": f"file:{path}",
                "kind": "file",
                "path": path,
                "sheet": "",
                "label": fname,
                "checked": all_c,
                "partial": any_c and not all_c,
                "expanded": True,
                "indent": 0,
                "error": "",
            })
            for sname, df in sheets.items():
                sel = self.sheet_sel.get((path, sname), True)
                rows.append({
                    "nodeId": f"sheet:{path}|{sname}",
                    "kind": "sheet",
                    "path": path,
                    "sheet": sname,
                    "label": f"{sname}  ({df.shape[1]} 列)",
                    "checked": sel,
                    "partial": False,
                    "expanded": False,
                    "indent": 1,
                    "error": "",
                })
        self._tree_model.reset_rows(rows)

    def _sync_tree_check_flags(self):
        """Update checked/partial without resetting the tree (keeps scroll)."""
        for i, row in enumerate(self._tree_model.flags_list()):
            kind = row["kind"]
            if kind == "error":
                continue
            if kind == "file":
                path = row["path"]
                flags = [
                    self.sheet_sel.get((path, s), True)
                    for s in self.file_data.get(path, {})
                    if s != "__ERROR__"
                ]
                all_c = all(flags) if flags else False
                any_c = any(flags) if flags else False
                self._tree_model.set_fields(i, {
                    "checked": all_c,
                    "partial": any_c and not all_c,
                })
            elif kind == "sheet":
                sel = bool(self.sheet_sel.get((row["path"], row["sheet"]), True))
                self._tree_model.set_fields(i, {"checked": sel, "partial": False})

    def _select_first_sheet(self):
        for row in self._tree_model.flags_list():
            if row["kind"] == "sheet":
                self.selectSheet(row["path"], row["sheet"])
                return

    @pyqtSlot(str, str)
    def selectSheet(self, path: str, sheet: str):
        self._show_sheet(path, sheet)

    @pyqtSlot(str, bool)
    def setSheetChecked(self, node_id: str, checked: bool):
        row = self._find_tree(node_id)
        if not row:
            return
        if row["kind"] == "sheet":
            self.sheet_sel[(row["path"], row["sheet"])] = checked
        elif row["kind"] == "file":
            path = row["path"]
            for sname in self.file_data.get(path, {}):
                if sname == "__ERROR__":
                    continue
                self.sheet_sel[(path, sname)] = checked
        self._sync_tree_check_flags()
        self._refresh_common_cols()
        self._refresh_output_columns()

    @pyqtSlot()
    def selectAllSheets(self):
        for key in list(self.sheet_sel):
            self.sheet_sel[key] = True
        self._sync_tree_check_flags()
        self._refresh_common_cols()
        self._refresh_output_columns()

    @pyqtSlot()
    def clearAllSheets(self):
        for key in list(self.sheet_sel):
            self.sheet_sel[key] = False
        self._sync_tree_check_flags()
        self._refresh_common_cols()
        self._refresh_output_columns()

    @pyqtSlot(int, bool)
    def setColumnChecked(self, index: int, checked: bool):
        row = self._column_model.row_at(index)
        if not row or not self._current_key:
            return
        self._column_model.set_field(index, "checked", checked)
        path, sname = self._current_key
        name = row["name"]
        sel = list(self.col_sel.get((path, sname), []))
        if checked:
            if name not in sel:
                sel.append(name)
        else:
            sel = [c for c in sel if c != name]
        self.col_sel[(path, sname)] = sel
        df = self.file_data[path].get(sname)
        if df is not None:
            self._refresh_preview(df, sel)
        self._refresh_output_columns()

    @pyqtSlot()
    def selectAllColumns(self):
        if not self._current_key:
            return
        path, sname = self._current_key
        df = self.file_data[path][sname]
        self.col_sel[(path, sname)] = list(df.columns)
        self._building = True
        self._column_model.sync_rows(
            [{"name": c, "checked": True} for c in df.columns],
            identity_key="name",
        )
        self._building = False
        self._refresh_preview(df, self.col_sel[(path, sname)])
        self._refresh_output_columns()

    @pyqtSlot()
    def deselectAllColumns(self):
        if not self._current_key:
            return
        path, sname = self._current_key
        df = self.file_data[path][sname]
        self.col_sel[(path, sname)] = []
        self._building = True
        self._column_model.sync_rows(
            [{"name": c, "checked": False} for c in df.columns],
            identity_key="name",
        )
        self._building = False
        self._refresh_preview(df, [])
        self._refresh_output_columns()

    @pyqtSlot(int, bool)
    def setCommonColumnChecked(self, index: int, checked: bool):
        self._common_column_model.set_field(index, "checked", checked)
        self._common_dirty = True
        # 勾选即应用到所有副表
        self._apply_common_columns_to_sheets(show_empty_toast=False)

    @pyqtSlot()
    def selectAllCommonColumns(self):
        rows = self._common_column_model.flags_list()
        self._common_column_model.reset_rows(
            [{"name": r["name"], "checked": True} for r in rows])
        self._common_dirty = True
        self._apply_common_columns_to_sheets(show_empty_toast=False)

    @pyqtSlot()
    def clearCommonColumns(self):
        rows = self._common_column_model.flags_list()
        self._common_column_model.reset_rows(
            [{"name": r["name"], "checked": False} for r in rows])
        self._common_dirty = True
        self._apply_common_columns_to_sheets(show_empty_toast=False)

    @pyqtSlot()
    def applyCommonColumns(self):
        self._common_dirty = True
        self._apply_common_columns_to_sheets(show_empty_toast=True)

    def _apply_common_columns_to_sheets(self, show_empty_toast: bool = True):
        selected = {
            r["name"] for r in self._common_column_model.flags_list() if r["checked"]
        }
        if not selected:
            if show_empty_toast:
                self.toast.emit("提示", "请先在共有列中勾选要保留的列。")
                return
            # 清空勾选：恢复各副表为全列
            for path, sname in self._checked_sheet_keys():
                df = self.file_data[path].get(sname)
                if df is None:
                    continue
                self.col_sel[(path, sname)] = list(df.columns)
        else:
            for path, sname in self._checked_sheet_keys():
                df = self.file_data[path].get(sname)
                if df is None:
                    continue
                colset = set(df.columns)
                if self._export_column_order:
                    ordered = [c for c in self._export_column_order
                               if c in selected and c in colset]
                    for c in df.columns:
                        if c in selected and c not in ordered:
                            ordered.append(c)
                    self.col_sel[(path, sname)] = ordered
                else:
                    self.col_sel[(path, sname)] = [c for c in df.columns if c in selected]
        if self._current_key:
            self._show_sheet(*self._current_key)
        self._refresh_output_columns()


    @pyqtSlot(int, int)
    def reorderPreviewColumn(self, from_index: int, to_index: int):
        """Drag preview header: reorder selected columns (synced to all sheets)."""
        headers = list(self._preview_headers)
        n = len(headers)
        if n == 0 or from_index == to_index:
            return
        if not (0 <= from_index < n and 0 <= to_index < n):
            return
        col = headers.pop(from_index)
        headers.insert(to_index, col)
        self._apply_preview_column_order(headers)

    def _apply_preview_column_order(self, ordered: list[str]):
        # Canonical export order (survives common-column re-apply)
        others = [c for c in self._export_column_order if c not in ordered]
        self._export_column_order = list(ordered) + others
        order_rank = {c: i for i, c in enumerate(self._export_column_order)}
        for key, cols in list(self.col_sel.items()):
            selected = set(cols)
            head = [c for c in self._export_column_order if c in selected]
            tail = [c for c in cols if c not in order_rank]
            self.col_sel[key] = head + tail
        self._refresh_output_columns()
        if self._current_key:
            self._show_sheet(*self._current_key)

    @pyqtSlot()
    def addSortRule(self):
        if self._sort_rule_model.rowCount() >= MAX_SORT_RULES:
            return
        cols = self._output_columns
        idx = self._sort_rule_model.rowCount() + 1
        rows = self._sort_rule_model.flags_list()
        rows.append({
            "ruleNo": idx,
            "column": cols[0] if cols else "",
            "ascending": True,
            "dirLabel": "升序",
        })
        self._sort_rule_model.reset_rows(rows)
        self.canAddSortChanged.emit()
        self._refresh_current_preview()

    @pyqtSlot(int)
    def removeSortRule(self, index: int):
        rows = self._sort_rule_model.flags_list()
        if len(rows) <= 1 or not (0 <= index < len(rows)):
            return
        rows.pop(index)
        for i, r in enumerate(rows, start=1):
            r["ruleNo"] = i
        self._sort_rule_model.reset_rows(rows)
        self.canAddSortChanged.emit()
        self._refresh_current_preview()

    @pyqtSlot(int, str)
    def setSortRuleColumn(self, index: int, column: str):
        self._sort_rule_model.set_field(index, "column", column)
        self._refresh_current_preview()

    @pyqtSlot(int, int)
    def setSortRuleDir(self, index: int, dir_index: int):
        asc = dir_index == 0
        self._sort_rule_model.set_field(index, "ascending", asc)
        self._sort_rule_model.set_field(index, "dirLabel", "升序" if asc else "降序")
        self._refresh_current_preview()

    @pyqtSlot()
    def confirm(self):
        if self._common_dirty:
            self._apply_common_columns_to_sheets(show_empty_toast=False)
        sels = self.get_selections()
        if not sels:
            self.toast.emit("警告", "没有选中任何副表或列，请检查配置。")
            return
        self._selections_cache = sels
        self._dedupe_cache = self.get_dedupe_col()
        self._sort_rules_cache = self.get_sort_rules()
        self.accepted.emit()

    @pyqtSlot()
    def cancel(self):
        self.rejected.emit()

    def take_result(self):
        return self._selections_cache, self._dedupe_cache, self._sort_rules_cache

    def get_selections(self):
        result = []
        for path, sheets in self.file_data.items():
            for sname, df in sheets.items():
                if sname == "__ERROR__" or not hasattr(df, "columns"):
                    continue
                if not self.sheet_sel.get((path, sname), True):
                    continue
                sel_cols = list(self.col_sel.get((path, sname), list(df.columns)))
                colset = set(df.columns)
                sel_set = set(sel_cols)
                if self._export_column_order:
                    ordered = [c for c in self._export_column_order
                               if c in sel_set and c in colset]
                    for c in sel_cols:
                        if c in colset and c not in ordered:
                            ordered.append(c)
                else:
                    ordered = [c for c in sel_cols if c in colset]
                if ordered:
                    result.append((path, sname, ordered))
        return result

    def get_dedupe_col(self):
        if self._dedupe_enabled:
            return self._dedupe_col or None
        return None

    def get_sort_rules(self):
        if not self._sort_enabled:
            return []
        primary_mode = SORT_MODE_BY_LABEL.get(self._sort_mode_label, "text")
        rules = []
        for i, row in enumerate(self._sort_rule_model.flags_list()):
            col = row.get("column") or ""
            if not col:
                continue
            mode = primary_mode if i == 0 else "auto"
            rules.append((col, bool(row.get("ascending", True)), mode))
        return rules

    def _find_tree(self, node_id: str):
        for r in self._tree_model.flags_list():
            if r["nodeId"] == node_id:
                return r
        return None

    def _checked_sheet_keys(self):
        return [
            (path, sname)
            for path, sheets in self.file_data.items()
            for sname, df in sheets.items()
            if sname != "__ERROR__"
            and hasattr(df, "columns")
            and self.sheet_sel.get((path, sname), True)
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
        prev = {r["name"] for r in self._common_column_model.flags_list() if r["checked"]}
        self._common_column_model.sync_rows([
            {"name": c, "checked": (c in prev) if prev else True}
            for c in cols
        ], identity_key="name")
        if self._common_dirty:
            self._apply_common_columns_to_sheets(show_empty_toast=False)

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
        if not self._export_column_order:
            self._export_column_order = list(all_cols)
        else:
            known = set(self._export_column_order)
            self._export_column_order = (
                [c for c in self._export_column_order if c in all_cols]
                + [c for c in all_cols if c not in known]
            )
        self._output_columns = all_cols
        self.outputColumnsChanged.emit()
        if self._dedupe_col not in all_cols:
            self._dedupe_col = all_cols[0] if all_cols else ""
            self.dedupeColChanged.emit()
        rows = self._sort_rule_model.flags_list()
        changed = False
        for r in rows:
            if r.get("column") not in all_cols:
                r["column"] = all_cols[0] if all_cols else ""
                changed = True
        if changed:
            self._sort_rule_model.reset_rows(rows)
        self.canAddSortChanged.emit()

    def _ensure_initial_sort_rule(self):
        if self._sort_rule_model.rowCount() == 0:
            cols = self._output_columns
            self._sort_rule_model.reset_rows([{
                "ruleNo": 1,
                "column": cols[0] if cols else "",
                "ascending": True,
                "dirLabel": "升序",
            }])
            self.canAddSortChanged.emit()

    def _show_sheet(self, path: str, sname: str):
        prev = self._current_key
        self._current_key = (path, sname)
        if prev != self._current_key:
            self.currentSheetChanged.emit()
        df = self.file_data[path].get(sname)
        if df is None:
            return
        selected = list(self.col_sel.get((path, sname), list(df.columns)))
        selected_set = set(selected)
        self._building = True
        self._column_model.sync_rows(
            [{"name": c, "checked": c in selected_set} for c in df.columns],
            identity_key="name",
        )
        self._building = False
        self._refresh_preview(df, selected)

    def _refresh_current_preview(self):
        if not self._current_key:
            return
        path, sname = self._current_key
        df = self.file_data[path].get(sname)
        if df is not None:
            self._refresh_preview(df, list(self.col_sel.get((path, sname), [])))

    def _refresh_preview(self, df, selected_cols):
        # Prefer explicit list order (drag-reorder); fall back to df column order
        if isinstance(selected_cols, (list, tuple)):
            colset = set(df.columns)
            ordered = [c for c in selected_cols if c in colset]
        else:
            ordered = [c for c in df.columns if c in selected_cols]
        preview = df[ordered].copy() if ordered else pd.DataFrame()
        if not preview.empty and self._sort_enabled:
            rules = self.get_sort_rules()
            if rules:
                preview = apply_sort_to_dataframe(preview, rules)
        preview = preview.head(5)
        headers = list(preview.columns)
        rows = []
        for row in preview.itertuples(index=False):
            cells = []
            for val in row:
                v = "" if pd.isna(val) or str(val) == "nan" else str(val)
                cells.append(v)
            rows.append(cells)

        widths = []
        for ci, h in enumerate(headers):
            w = max(80, min(280, len(str(h)) * 12 + 24))
            for row in rows:
                if ci < len(row):
                    w = max(w, min(280, len(str(row[ci])) * 10 + 24))
            widths.append(int(w))

        self._preview_headers = headers
        self._preview_rows = rows
        self._preview_col_widths = widths
        self.previewHeadersChanged.emit()
        self.previewRowsChanged.emit()
        self.previewColWidthsChanged.emit()

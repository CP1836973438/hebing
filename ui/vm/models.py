"""QML 列表模型与简单角色封装。"""
from __future__ import annotations

from PyQt6.QtCore import QAbstractListModel, QModelIndex, Qt, pyqtSignal


class DictListModel(QAbstractListModel):
    """通用 dict 行列表，role 名为键名。"""

    dataChangedExtra = pyqtSignal()

    def __init__(self, roles: list[str], parent=None):
        super().__init__(parent)
        self._roles = roles
        self._rows: list[dict] = []
        self._role_map = {Qt.ItemDataRole.UserRole + i: r for i, r in enumerate(roles)}

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self._rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self._rows)):
            return None
        key = self._role_map.get(role)
        if key is None:
            return None
        return self._rows[index.row()].get(key)

    def roleNames(self):
        return {k: v.encode("utf-8") for k, v in self._role_map.items()}

    def reset_rows(self, rows: list[dict]):
        self.beginResetModel()
        self._rows = [dict(r) for r in rows]
        self.endResetModel()
        self.dataChangedExtra.emit()

    def row_at(self, i: int) -> dict | None:
        if 0 <= i < len(self._rows):
            return self._rows[i]
        return None

    def set_field(self, i: int, key: str, value):
        self.set_fields(i, {key: value})

    def set_fields(self, i: int, updates: dict):
        if not (0 <= i < len(self._rows)):
            return
        roles = []
        row = self._rows[i]
        for key, value in updates.items():
            if row.get(key) == value:
                continue
            row[key] = value
            role = next((r for r, n in self._role_map.items() if n == key), None)
            if role is not None:
                roles.append(role)
        if not roles:
            return
        idx = self.index(i, 0)
        self.dataChanged.emit(idx, idx, roles)
        self.dataChangedExtra.emit()

    def sync_rows(self, rows: list[dict], identity_key: str | None = None):
        """Same-length same-identity: patch in place (keeps ListView/GridView scroll)."""
        incoming = [dict(r) for r in rows]
        if (
            identity_key
            and self._rows
            and len(self._rows) == len(incoming)
            and all(
                self._rows[i].get(identity_key) == incoming[i].get(identity_key)
                for i in range(len(incoming))
            )
        ):
            for i, r in enumerate(incoming):
                self.set_fields(i, r)
            return
        self.reset_rows(incoming)

    def flags_list(self) -> list[dict]:
        return self._rows

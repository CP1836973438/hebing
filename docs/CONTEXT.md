# 项目上下文

更新：2026-08-18

## 当前目标
- 2.1.0 已本地归档；打包装测试预览勾选修复。

## 已拍板
- UI 用 QML；版号真源 `version.py`。详见 docs/ADR/0001、0002。
- 四段旧号下次可交付改为三段：本版从 `2.0.4.3` 基线 `2.0.4` 升为 `2.1.0`。
- 副表行勾选框被行 MouseArea 盖住 → 勾选区与行点击分离；树勾选就地改 `checked`/`partial`，不 `resetModel`。
- 打包用 `.venv-pack` + `requirements.txt`；spec 不再 collect 未使用的 cryptography。

## 踩过的坑
- 树行 `MouseArea.leftMargin` 写死 28，副表 indent=1 后勾选框右半被盖住：点到的是选中预览，不是勾选。
- `setSheetChecked` 里 `_rebuild_tree()` + `_show_sheet()` 会 `beginResetModel`，ListView/GridView 滚回顶部。
- 文件节点 `partial && !checked` 时点一下会发 `toggled(true)`，半选变全选而不是清空。

## 未决 / 下一步
- 总控测打包版勾选/滚动后反馈。
- 未要求同步 GitHub。

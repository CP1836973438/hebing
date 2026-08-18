# 项目上下文

更新：2026-08-18

## 当前目标
- 2.2.0：当前副表高亮、悬停滚动条、文件列表不回顶、打包瘦身、删旧 Widgets。

## 已拍板
- UI 用 QML；版号真源 `version.py`。详见 docs/ADR/0001、0002。
- 四段旧号已改为三段：`2.1.0` → `2.2.0`。
- 副表勾选与行点击分离；树勾选就地改 flag，不 `resetModel`。
- 打包用 `.venv-pack` + `requirements.txt`；spec 走官方 hook，不 `collect_all`。
- 毛玻璃 `DwmMargins` 放在 `utils/app_icon.py`，不再依赖已删的 widgets。

## 踩过的坑
- 树行 MouseArea 盖住勾选框 → 点成「选中预览」而不是勾选。
- `reset_rows` 会把 ListView 滚回顶部。
- spec `collect_all(pandas/numpy)` 会分析并打入 tests，打包慢、exe 大。
- 覆盖 `dist/*.exe` 时若旧包还在运行会 WinError 5。

## 未决 / 下一步
- 总控测 2.2.0（高亮 / 悬停滚动条 / 文件列表滚动）。
- 未要求同步 GitHub；本地标签仍为上一档时需补 `v2.2.0`。

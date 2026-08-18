# ADR 0001：UI 迁至 QML

- **状态**：已采纳
- **日期**：2026-07-20
- **决策人**：小架 / 小品（用户确认「一步到位用 QML」）

## 背景

原 PyQt Widgets UI 存在勾选手感差、下拉选项重叠、交互动画不足等问题。用户要求按现有布局整体用 QML 重写。

## 决策

采用 **QML + Python ViewModel**，业务逻辑不迁出 Python。

## 方案对比

| 方案 | 优点 | 缺点 |
|------|------|------|
| A. 打磨 Widgets | 改动小 | 动画与控件上限仍低 |
| B. 整页 QML（采纳） | 交互/动画可控、布局灵活 | 一次性迁移成本高 |
| C. 混合 QQuickWidget | 可渐进 | 无边框/模糊/圆角更难统一 |

## 后果

- 入口改为 `QQmlApplicationEngine`；旧 Widgets 入口文件已删除（`ui/main_window.py` / `preview_dialog.py` / `styles.py` / `widgets.py`）
- 须打包 `qml/`；须设置 `QT_QUICK_CONTROLS_STYLE=Basic`
- 模型必须 `pyqtProperty` 暴露，否则 QML 侧空白

## 相关

- CHANGELOG `2.0.0.0`
- `docs/ARCHITECTURE.md`

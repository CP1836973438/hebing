# 架构说明

## 总览

```
┌─────────────────────────────────────────┐
│  QML（MainWindow / PreviewWindow）       │
│  Hebing 组件：Theme / App* / TypeIcon   │
└─────────────────┬───────────────────────┘
                  │ contextProperty / Signal-Slot
┌─────────────────▼───────────────────────┐
│  ViewModel（ui/vm）                      │
│  MainVM · PreviewVM · DictListModel      │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  业务（core / workers / exporters）      │
│  合并 · 排序 · Excel/PNG 导出            │
└─────────────────────────────────────────┘
```

## UI 层（QML）

| 文件 | 职责 |
|------|------|
| `qml/MainWindow.qml` | 主窗：文件列表、选项、合并、日志 |
| `qml/PreviewWindow.qml` | 预览：树、共有列、列网格、预览表、去重/排序 |
| `qml/Hebing/*` | 设计令牌与可复用控件（含 `HoverScrollBar`：悬停显、移开隐） |

要点：

- 无边框窗口 + 透明底；圆角靠 QML `radius` + Win11 DWM 圆角属性
- 样式强制 Basic，规避 Windows Quick Controls 插件 DLL 问题
- 列表数据一律走 Python `DictListModel`，须用 `@pyqtProperty(QObject)` 暴露

## ViewModel

| 类 | 职责 |
|----|------|
| `MainVM` | 文件增删、拖放、打开预览、调度 `MergeWorker`、原生图标/模糊/圆角 |
| `PreviewVM` | 读表头预览、副表/列勾选、共有列、去重/排序规则、确认结果 |
| `DictListModel` | 通用 dict 行模型。勾选用 `set_fields` / `sync_rows`；文件列表用 `append_row` / `remove_row` / `move_row`，避免 `reset_rows` 把滚动打回顶部 |

## 业务层

- `core/merge.py`：按选区合并
- `core/sorting.py`：文本 / 自然 / 数值 / 日期及 `auto` 推断
- `workers/merge_worker.py`：后台线程，信号回传日志与完成
- `exporters/`：xlsx / png

## 打包

- Spec：`icon='hb.ico'`、`version='hb_file_info.txt'`、`datas` 含 `qml/` 与 `hb.ico`
- 依赖交给 PyInstaller 官方 hook，**不要** `collect_all(pandas/numpy)`（会把 tests 打进包）
- 运行时资源：`resource_path` / `sys._MEIPASS`

## 版号

见 `.cursor/rules/version.mdc`：`version.py` 为唯一真源。

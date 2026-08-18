# Excel 多副表智能整合系统

Excel 多文件、多副表合并工具：勾选副表与列、去重、多条件排序，导出 Excel 或 PNG。

当前版本见 `version.py` → `__version__`（现 **2.2.0**）。

## 技术栈

| 层 | 技术 |
|----|------|
| UI | **QML**（Qt Quick Controls Basic） |
| 桥接 | PyQt6 `QObject` ViewModel + `QAbstractListModel` |
| 业务 | Python / pandas / openpyxl |
| 打包 | PyInstaller（`Excel多副表智能整合系统.spec`） |

## 目录结构

```
hebing/
├── main.py                 # 入口：QApplication + QQmlApplicationEngine
├── version.py              # 版号唯一真源
├── hb.ico / hb_file_info.txt
├── qml/
│   ├── MainWindow.qml
│   ├── PreviewWindow.qml
│   └── Hebing/             # Theme、控件、TypeIcon
├── ui/vm/                  # MainVM / PreviewVM / DictListModel
├── core/                   # 合并、排序逻辑
├── workers/                # 后台合并线程
├── exporters/
├── docs/                   # 文档（CHANGELOG / ADR / 架构）
└── Excel多副表智能整合系统.spec
```

## 本地运行

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

环境变量（入口已默认设置）：`QT_QUICK_CONTROLS_STYLE=Basic`（避免 Windows 样式插件缺 DLL）。

## 打包

须用**只装过 `requirements.txt` 的干净环境**（推荐 `.venv-pack/`），不要用日常 `.venv`。

```powershell
python -m venv .venv-pack
.\.venv-pack\Scripts\pip install -r requirements.txt
.\.venv-pack\Scripts\pyinstaller --clean --noconfirm "Excel多副表智能整合系统.spec"
```

产物在 `dist/`（不进 Git）。须确保 spec 的 `datas` 含 `hb.ico` 与 `qml/`。

## 文档

| 文档 | 说明 |
|------|------|
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | 版本变更记录（每次可交付改进须追加） |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 架构与模块说明 |
| [docs/ADR/0001-qml-ui.md](docs/ADR/0001-qml-ui.md) | UI 迁 QML 决策 |
| [docs/ADR/0002-versioning-and-packaging.md](docs/ADR/0002-versioning-and-packaging.md) | 版号与打包资源 |

## 协作约定（小文）

**每次可交付改进完成后**，须同步：

1. 按规则递增 `version.py` 及 `hb_file_info.txt`
2. 在 `docs/CHANGELOG.md` 追加条目（What / Why）
3. 若有架构取舍，新增或更新 `docs/ADR/`
4. 结构有变时更新本 README 与 `docs/ARCHITECTURE.md`

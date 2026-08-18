# ADR 0002：版号与打包资源

- **状态**：已采纳
- **日期**：2026-07-20
- **决策人**：小文 / 小架

## 背景

打包 exe 缺少 Windows 文件属性版号；任务栏图标需运行时与打包双重保证。

## 决策

| 项 | 约定 |
|----|------|
| 版号真源 | `version.py` → `__version__` |
| exe 属性 | `hb_file_info.txt` → PyInstaller `version=` |
| 图标 | `hb.ico` → `icon=` + `datas`；运行时 `WM_SETICON` |
| QML | `datas=[(..., ('qml','qml'))]` |

## 后果

- 每次可交付变更须同步真源、file_info、CHANGELOG
- 暴露点表维护于 `.cursor/rules/version.mdc`

## 相关

- CHANGELOG `1.0.0.0` 起
- `.cursor/rules/version.mdc`、`.cursor/rules/docs.mdc`

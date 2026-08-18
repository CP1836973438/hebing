from PyQt6.QtCore import QThread, pyqtSignal

from core.merge import build_merged_dataframe
from exporters.excel_exporter import export_dataframe_to_excel
from exporters.png_exporter import export_dataframe_to_png


class MergeWorker(QThread):
    log = pyqtSignal(str)   # 日志行
    done = pyqtSignal(str, int, int)   # save_path, rows, cols
    error = pyqtSignal(str)

    def __init__(self, selections, dedupe_col, sort_rules, save_path,
                 output_format, add_source, autofit):
        super().__init__()
        self.selections = selections   # [(path, sname, [cols])]
        self.dedupe_col = dedupe_col
        self.sort_rules = sort_rules   # [(col, ascending, mode), ...]
        self.save_path = save_path
        self.output_format = output_format
        self.add_source = add_source
        self.autofit = autofit

    def run(self):
        try:
            merged = build_merged_dataframe(
                self.selections,
                self.dedupe_col,
                self.sort_rules,
                self.add_source,
                self.log.emit,
            )

            if self.output_format == "png":
                self.log.emit("🖼️ 正在写入 PNG 图片...")
                export_dataframe_to_png(merged, self.save_path)
            else:
                self.log.emit("📝 正在写入 Excel 文件...")
                export_dataframe_to_excel(merged, self.save_path, self.autofit)

            self.done.emit(self.save_path, len(merged), len(merged.columns))

        except Exception as e:
            self.error.emit(str(e))

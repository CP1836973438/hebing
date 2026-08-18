import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


def export_dataframe_to_excel(df, save_path, autofit=True):
    """将合并结果写入带基础样式的 Excel 工作簿。"""
    with pd.ExcelWriter(save_path, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name="整合合并结果")
        ws = writer.sheets["整合合并结果"]

        thin = Side(border_style="thin", color="D1D1D6")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        center = Alignment(horizontal="center", vertical="center")
        h_font = Font(name="Microsoft YaHei", size=12, bold=True, color="1C1C1E")
        h_fill = PatternFill(start_color="F2F2F7", end_color="F2F2F7", fill_type="solid")
        d_font = Font(name="Microsoft YaHei", size=11, bold=False, color="3A3A3C")

        for ri, row in enumerate(
                ws.iter_rows(min_row=1, max_row=ws.max_row,
                             min_col=1, max_col=ws.max_column)):
            for cell in row:
                cell.border = border
                cell.alignment = center
                cell.font = h_font if ri == 0 else d_font
                if ri == 0:
                    cell.fill = h_fill

        if autofit:
            for col in ws.columns:
                # 只取前 1000 行采样，大文件也能快速完成
                sample = list(col[:1001])
                max_len = max(len(str(c.value or '')) for c in sample)
                col_letter = col[0].column_letter
                ws.column_dimensions[col_letter].width = min(max(max_len + 5, 12), 55)

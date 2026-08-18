import pandas as pd
from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPen


def dataframe_value_to_text(value):
    if pd.isna(value):
        return ""
    text = str(value)
    return "" if text.lower() == "nan" else text


def export_dataframe_to_png(df, save_path):
    """将完整合并结果绘制为 PNG 表格。"""
    columns = [str(c) for c in df.columns]
    rows = [
        [dataframe_value_to_text(value) for value in row]
        for row in df.itertuples(index=False, name=None)
    ]

    header_font = QFont("Microsoft YaHei", 11)
    header_font.setBold(True)
    body_font = QFont("Microsoft YaHei", 10)
    header_metrics = QFontMetrics(header_font)
    body_metrics = QFontMetrics(body_font)

    padding_x = 12
    padding_y = 7
    min_col_width = 90
    max_col_width = 260
    min_row_height = 30
    header_height = 34
    grid = 1

    col_widths = []
    sample_rows = rows[:1000]
    for col_idx, col_name in enumerate(columns):
        max_width = header_metrics.horizontalAdvance(col_name) + padding_x * 2
        for row in sample_rows:
            if col_idx < len(row):
                max_width = max(
                    max_width,
                    body_metrics.horizontalAdvance(row[col_idx]) + padding_x * 2
                )
        col_widths.append(min(max(max_width, min_col_width), max_col_width))

    text_flags = int(
        Qt.TextFlag.TextWordWrap.value |
        Qt.AlignmentFlag.AlignVCenter.value |
        Qt.AlignmentFlag.AlignHCenter.value
    )
    row_heights = []
    for row in rows:
        height = min_row_height
        for col_idx, text in enumerate(row):
            text_rect = QRect(0, 0, max(col_widths[col_idx] - padding_x * 2, 1), 100000)
            bounded = body_metrics.boundingRect(
                text_rect,
                text_flags,
                text
            )
            height = max(height, bounded.height() + padding_y * 2)
        row_heights.append(height)

    total_width = sum(col_widths) + grid
    total_height = header_height + sum(row_heights) + grid
    if total_width <= 0 or total_height <= 0:
        raise ValueError("PNG 图片尺寸无效")

    image = QImage(total_width, total_height, QImage.Format.Format_ARGB32)
    if image.isNull():
        raise ValueError("无法创建 PNG 图片，可能是数据量过大导致图片尺寸超限")

    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    try:
        border_pen = QPen(QColor("#D1D1D6"))
        header_fill = QColor("#F2F2F7")
        header_color = QColor("#1C1C1E")
        body_color = QColor("#3A3A3C")

        x = 0
        painter.setFont(header_font)
        painter.setPen(border_pen)
        for col_idx, col_name in enumerate(columns):
            width = col_widths[col_idx]
            rect = QRect(x, 0, width, header_height)
            painter.fillRect(rect, header_fill)
            painter.drawRect(rect)
            painter.setPen(header_color)
            painter.drawText(
                rect.adjusted(padding_x, padding_y, -padding_x, -padding_y),
                text_flags,
                col_name
            )
            painter.setPen(border_pen)
            x += width

        y = header_height
        painter.setFont(body_font)
        for row_idx, row in enumerate(rows):
            row_height = row_heights[row_idx]
            x = 0
            for col_idx, text in enumerate(row):
                width = col_widths[col_idx]
                rect = QRect(x, y, width, row_height)
                painter.drawRect(rect)
                painter.setPen(body_color)
                painter.drawText(
                    rect.adjusted(padding_x, padding_y, -padding_x, -padding_y),
                    text_flags,
                    text
                )
                painter.setPen(border_pen)
                x += width
            y += row_height
    finally:
        painter.end()

    if not image.save(save_path, "PNG"):
        raise ValueError("PNG 图片保存失败，请检查保存路径或文件权限")

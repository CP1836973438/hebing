import base64


def _svg_mark_data_uri(kind="check", stroke="#FFFFFF"):
    """仅绘制勾/横线，底色由 CSS background 控制，避免 image 溢出压字。"""
    if kind == "check":
        inner = (
            f'<path d="M3.6 7.1 L6.1 9.4 L10.4 4.6" fill="none" stroke="{stroke}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    else:
        inner = (
            f'<path d="M4 7 H10" stroke="{stroke}" stroke-width="1.6" '
            f'stroke-linecap="round"/>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">'
        f'{inner}</svg>'
    )
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"url(data:image/svg+xml;base64,{encoded})"


_CHECK_MARK = _svg_mark_data_uri("check")
_DASH_MARK  = _svg_mark_data_uri("dash")


def _indicator_stylesheet():
    """列表/树/复选框共用的勾选样式。"""
    return f"""
        QCheckBox {{
            spacing: 12px;
        }}
        QCheckBox::indicator,
        QGroupBox::indicator {{
            width: 14px;
            height: 14px;
            border-radius: 3px;
            background: #FFFFFF;
            border: 1px solid #AEAEB2;
        }}
        QTreeWidget::indicator,
        QListWidget::indicator {{
            width: 14px;
            height: 14px;
            border-radius: 3px;
            background: #FFFFFF;
            border: 1px solid #AEAEB2;
            margin-right: 8px;
        }}
        QCheckBox::indicator:unchecked:hover,
        QTreeWidget::indicator:unchecked:hover,
        QListWidget::indicator:unchecked:hover,
        QGroupBox::indicator:unchecked:hover {{
            background: #0071E3;
            border: 1px solid #005BB5;
            image: none;
        }}
        QCheckBox::indicator:checked,
        QTreeWidget::indicator:checked,
        QListWidget::indicator:checked,
        QGroupBox::indicator:checked {{
            background: #248A3D;
            border: 1px solid #1A7431;
            image: {_CHECK_MARK};
        }}
        QCheckBox::indicator:checked:hover,
        QTreeWidget::indicator:checked:hover,
        QListWidget::indicator:checked:hover,
        QGroupBox::indicator:checked:hover {{
            background: #1A7431;
            border: 1px solid #145A27;
            image: {_CHECK_MARK};
        }}
        QTreeWidget::indicator:indeterminate {{
            background: #248A3D;
            border: 1px solid #1A7431;
            image: {_DASH_MARK};
        }}
        QTreeWidget::indicator:indeterminate:hover {{
            background: #1A7431;
            border: 1px solid #145A27;
            image: {_DASH_MARK};
        }}
        QTreeWidget::indicator:checked:selected {{
            background: #248A3D;
            border: 1px solid #1A7431;
            image: {_CHECK_MARK};
        }}
        QTreeWidget::indicator:indeterminate:selected {{
            background: #248A3D;
            border: 1px solid #1A7431;
            image: {_DASH_MARK};
        }}
        QTreeWidget::indicator:unchecked:selected {{
            background: #FFFFFF;
            border: 1px solid #AEAEB2;
            image: none;
        }}
    """


# ── UI 工具 ───────────────────────────────────────────────────────────────
def style_combo_popup(combo):
    """确保下拉列表不透明、选项清晰可读。"""
    view = combo.view()
    view.setStyleSheet("""
        QAbstractItemView {
            background-color: #FFFFFF;
            color: #1C1C1E;
            border: 1px solid #C8C8CC;
            selection-background-color: #0071E3;
            selection-color: #FFFFFF;
            outline: 0;
        }
    """)
    popup = view.window()
    popup.setStyleSheet("background-color: #FFFFFF;")

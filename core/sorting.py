import re
import warnings

import pandas as pd


SORT_MODE_LABELS = [
    ("text",    "文本"),
    ("natural", "自然"),
    ("numeric", "数值"),
    ("date",    "日期"),
]
SORT_MODE_BY_LABEL = {label: key for key, label in SORT_MODE_LABELS}
SORT_LABEL_BY_MODE = {key: label for key, label in SORT_MODE_LABELS}
MAX_SORT_RULES = 5


def _is_blank(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return True
    text = str(value).strip()
    return not text or text.lower() == "nan"


def natural_sort_key(value):
    """
    自然排序键：按 `-` 分段；数字段按数值；纯字母段先比长度再比字典序。
    适用于 JSZJGLY_D2_501-A-05 / -B-05 / -AA-05 这类机柜位置编码。
    """
    if _is_blank(value):
        return (1, ())

    def mixed_token_key(token):
        sub = []
        for part in re.split(r"(\d+)", token):
            if not part:
                continue
            if part.isdigit():
                sub.append((0, int(part)))
            elif part.isalpha():
                sub.append((1, len(part), part.lower()))
            else:
                sub.append((2, part.lower()))
        return (2, tuple(sub))

    def segment_key(segment):
        if not segment:
            return (3, "")
        if segment.isdigit():
            return (0, int(segment))
        if segment.isalpha():
            return (1, len(segment), segment.lower())
        return mixed_token_key(segment)

    segments = str(value).strip().split("-")
    return (0, tuple(segment_key(seg) for seg in segments))


def sort_series_key(series, mode):
    """为单列生成排序键 Series。"""
    if mode == "text":
        return series.map(
            lambda v: (1, "") if _is_blank(v) else (0, str(v).strip().lower()))
    if mode == "natural":
        return series.map(natural_sort_key)
    if mode == "numeric":
        return pd.to_numeric(series, errors="coerce")
    if mode == "date":
        return pd.to_datetime(series, errors="coerce")
    return series.map(
        lambda v: (1, "") if _is_blank(v) else (0, str(v).strip().lower()))


def infer_sort_mode(series):
    """根据列数据自动推断排序模式（用于次要排序条件）。"""
    values = []
    for v in series:
        if _is_blank(v):
            continue
        values.append(str(v).strip())
    if not values:
        return "text"

    sample = values[:500]
    n = len(sample)

    numeric = sum(1 for v in sample if pd.notna(pd.to_numeric(v, errors="coerce")))
    if numeric / n >= 0.85:
        return "numeric"

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        dates = pd.to_datetime(pd.Series(sample), errors="coerce")
    if dates.notna().sum() / n >= 0.85:
        return "date"

    natural_like = sum(
        1 for v in sample
        if re.search(r"-[A-Za-z]+-", v) or re.search(r"\d+[A-Za-z]|[A-Za-z]+\d", v))
    if natural_like / n >= 0.4:
        return "natural"

    return "text"


def resolve_sort_mode(series, mode):
    if mode == "auto":
        return infer_sort_mode(series)
    return mode


def resolve_sort_rules(df, sort_rules):
    """将 sort_rules 中的 auto 模式解析为具体模式。"""
    resolved = []
    for col, asc, mode in sort_rules:
        if col not in df.columns:
            continue
        resolved.append((col, asc, resolve_sort_mode(df[col], mode)))
    return resolved


def apply_sort_to_dataframe(df, sort_rules):
    """
    多条件排序。
    sort_rules: [(column, ascending, mode), ...]
    mode 可为 text/natural/numeric/date/auto（auto 按列数据推断）。
    """
    if not sort_rules or df.empty:
        return df

    df = df.copy()
    temp_cols = []
    sort_by = []
    ascending = []
    for i, (col, asc, mode) in enumerate(sort_rules):
        if col not in df.columns:
            continue
        actual_mode = resolve_sort_mode(df[col], mode)
        temp = f"__sort_{i}__"
        df[temp] = sort_series_key(df[col], actual_mode)
        temp_cols.append(temp)
        sort_by.append(temp)
        ascending.append(asc)

    if not sort_by:
        return df

    df = df.sort_values(by=sort_by, ascending=ascending, na_position="last")
    return df.drop(columns=temp_cols)

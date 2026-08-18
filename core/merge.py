import os
from collections import defaultdict

import pandas as pd

from core.sorting import (
    SORT_LABEL_BY_MODE,
    apply_sort_to_dataframe,
    resolve_sort_rules,
)


def build_merged_dataframe(selections, dedupe_col, sort_rules, add_source, log_callback=None):
    """读取选择的工作表并返回完成去重、排序后的合并 DataFrame。"""
    def log(message):
        if log_callback:
            log_callback(message)

    # 用户拖拽/勾选产生的列顺序（按首次出现）
    preferred = []
    seen = set()
    for _path, _sname, cols in selections:
        for c in cols:
            if c not in seen:
                preferred.append(c)
                seen.add(c)

    by_path = defaultdict(list)
    for path, sname, cols in selections:
        by_path[path].append((sname, cols))

    frames = []
    for path, sheets in by_path.items():
        fname = os.path.basename(path)
        xl = pd.ExcelFile(path)
        for sname, cols in sheets:
            df = pd.read_excel(xl, sheet_name=sname, dtype=str)
            df.columns = [str(c).strip() for c in df.columns]
            df = df.dropna(how='all')
            valid = [c for c in cols if c in df.columns]
            df = df[valid]
            log(f"  ✓ {fname} › {sname}：{len(df)} 行，{len(valid)} 列")
            if add_source:
                df['来源文件'] = fname
                df['来源副表'] = sname
            frames.append(df)

    if not frames:
        raise ValueError("没有读取到任何有效数据")

    merged = pd.concat(frames, ignore_index=True)

    source_extras = [c for c in ("来源文件", "来源副表") if c in merged.columns]
    ordered = [c for c in preferred if c in merged.columns and c not in source_extras]
    rest = [c for c in merged.columns if c not in ordered and c not in source_extras]
    if ordered or rest or source_extras:
        merged = merged[ordered + rest + source_extras]

    if dedupe_col and dedupe_col in merged.columns:
        before = len(merged)
        merged = merged.drop_duplicates(subset=[dedupe_col])
        removed = before - len(merged)
        log(f"  🔄 去重（依据列：{dedupe_col}）：删除 {removed} 条重复行")

    if sort_rules:
        valid_rules = [
            (c, a, m) for c, a, m in sort_rules if c in merged.columns]
        if valid_rules:
            resolved = resolve_sort_rules(merged, valid_rules)
            merged = apply_sort_to_dataframe(merged, resolved)
            parts = []
            for col, asc, mode in resolved:
                dir_txt = "升序" if asc else "降序"
                mode_txt = SORT_LABEL_BY_MODE.get(mode, mode)
                parts.append(f"{col}({dir_txt}/{mode_txt})")
            log(f"  ↕ 排序：{' → '.join(parts)}")

    return merged

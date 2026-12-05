"""Raw-cell reader and header auto-detection for Fleet Data - Insight Raw workbooks."""
from __future__ import annotations

import pandas as pd


def preview_insight_raw_rows(file_path, sheet_name, max_rows: int = 12) -> tuple[list[list[str]], int]:
    """Return preview rows (1-based row previews) and auto-detected 1-based header row."""
    raw = pd.read_excel(file_path, sheet_name=sheet_name, header=None, nrows=max_rows, dtype=object)
    rows: list[list[str]] = []
    suggested_row = 2
    found_sn = False
    for r_idx in range(len(raw)):
        vals = [
            "" if pd.isna(v) else str(v).strip()
            for v in raw.iloc[r_idx, :min(8, raw.shape[1])].tolist()
        ]
        rows.append(vals)
        if not found_sn:
            joined = " ".join(v.casefold().replace("_", "").replace(" ", "") for v in vals)
            if any(tok in joined for tok in ("serialnumber", "serialno", "unitid")) or any(
                v.strip().casefold() in {"sn", "serial", "serialnumber", "serial number"} for v in vals
            ):
                suggested_row = r_idx + 1
                found_sn = True
    return rows, suggested_row


def read_insight_raw_sheet(file_path, sheet_name, header_row=2):
    """Load cells as objects and use the user-selected 1-based Excel header row."""
    try:
        raw = pd.read_excel(file_path, sheet_name=sheet_name, header=None, dtype=object)
    except Exception as exc:
        raise ValueError(f"Could not read Insight Raw worksheet '{sheet_name}': {exc}") from exc

    if not isinstance(raw, pd.DataFrame):
        raise ValueError("Insight Raw worksheet did not produce a tabular result.")
    try:
        row_number = int(header_row)
    except (TypeError, ValueError) as exc:
        raise ValueError("Header row must be a whole-number Excel row index.") from exc
    if row_number < 1 or row_number > len(raw.index):
        raise ValueError(f"Header row {row_number} is outside the worksheet (1–{len(raw.index)}).")
    if raw.shape[1] < 3:
        raise ValueError("Insight Raw worksheet must have at least three columns (A-C).")

    header_index = row_number - 1
    header = raw.iloc[header_index].tolist()
    if all(pd.isna(value) or not str(value).strip() for value in header):
        raise ValueError(f"Insight Raw header row {row_number} is empty.")

    column_names = []
    seen_counts: dict[str, int] = {}
    for index, value in enumerate(header):
        if pd.isna(value) or not str(value).strip():
            base = f"Unnamed: {index}"
        else:
            base = str(value).strip()
        if base in seen_counts:
            seen_counts[base] += 1
            column_names.append(f"{base}.{seen_counts[base]}")
        else:
            seen_counts[base] = 0
            column_names.append(base)

    # Keep the selected row as column names; remove metadata/blank rows where Column C is empty.
    data = raw.iloc[header_index + 1:].copy()
    column_c = data.iloc[:, 2]
    keep = column_c.notna() & column_c.astype(str).str.strip().ne("")
    data = data.loc[keep].copy()
    data.columns = column_names
    return data.reset_index(drop=True)

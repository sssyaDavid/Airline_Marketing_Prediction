"""Utility: column normalization and CSV file discovery."""
import os
import re
from pathlib import Path
from typing import List, Tuple

import pandas as pd


def normalize_column_name(col: str) -> str:
    if not isinstance(col, str):
        col = str(col)
    s = col.strip().lower()
    s = re.sub(r"\s+", "_", s)
    return s


def normalize_dataframe_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [normalize_column_name(c) for c in df.columns]
    return df


def find_table_csv_files(base_path: str = None) -> Tuple[str, str]:
    """Find route-level (citymarketid_1, citymarketid_2) and market-level (citymarketid, markets) CSVs."""
    if base_path is None:
        base_path = os.getcwd()
    base = Path(base_path)
    search_dirs = [base, base / "data", base.parent, base.parent / "stat5243" / "midterm"]
    candidates: List[Path] = []
    for d in search_dirs:
        if not d.exists():
            continue
        for f in d.iterdir():
            if f.suffix.lower() != ".csv":
                continue
            name = f.name.lower().replace(" ", "")
            if "table1" in name or "table2" in name or "table_1" in name or "table_2" in name:
                candidates.append(f)
    if not candidates:
        raise FileNotFoundError("No table*.csv found. Place table1.csv and table2.csv in project or data folder.")
    route_path = market_path = None
    for path in candidates:
        try:
            head = pd.read_csv(path, nrows=1, encoding="utf-8", on_bad_lines="skip")
        except Exception:
            try:
                head = pd.read_csv(path, nrows=1, encoding="latin-1", on_bad_lines="skip")
            except Exception:
                continue
        head = normalize_dataframe_columns(head)
        cols = set(head.columns)
        if "citymarketid_1" in cols and "citymarketid_2" in cols:
            route_path = str(path)
        elif "citymarketid" in cols and "markets" in cols and "citymarketid_2" not in cols:
            market_path = str(path)
    if route_path is None:
        raise FileNotFoundError("Could not find route-level CSV (citymarketid_1, citymarketid_2).")
    if market_path is None:
        raise FileNotFoundError("Could not find market-level CSV (citymarketid, markets).")
    return route_path, market_path

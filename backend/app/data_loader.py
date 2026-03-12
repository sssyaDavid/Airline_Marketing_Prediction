"""Data loading and cleaning."""
import os
from typing import Optional, Tuple

import pandas as pd

from .utils import find_table_csv_files, normalize_dataframe_columns


def _read_csv_robust(path: str) -> pd.DataFrame:
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            return pd.read_csv(path, encoding=encoding, on_bad_lines="skip", low_memory=False)
        except Exception:
            continue
    raise ValueError(f"Could not read {path}")


def load_raw_data(base_path: Optional[str] = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    if base_path is None:
        base_path = os.getcwd()
    route_path, market_path = find_table_csv_files(base_path)
    route_df = normalize_dataframe_columns(_read_csv_robust(route_path))
    market_df = normalize_dataframe_columns(_read_csv_robust(market_path))
    return route_df, market_df


def clean_route_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates().copy()
    for col in ("year", "quarter"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    for col in ("nsmiles", "passengers", "fare", "large_ms", "citymarketid_1", "citymarketid_2"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "fare" in df.columns:
        df = df[df["fare"].notna() & (df["fare"] > 0)]
    if "passengers" in df.columns:
        df = df[df["passengers"].notna() & (df["passengers"] >= 0)]
    return df.reset_index(drop=True)


def clean_market_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates().copy()
    for col in ("year", "quarter"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    for col in ("citymarketid", "markets", "cur_passengers", "cur_fare", "distance", "ly_passengers", "ly_fare"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.reset_index(drop=True)


def get_cleaned_data(base_path: Optional[str] = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    route_df, market_df = load_raw_data(base_path)
    return clean_route_df(route_df), clean_market_df(market_df)

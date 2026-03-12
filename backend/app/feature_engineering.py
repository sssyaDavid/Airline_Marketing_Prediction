"""Feature engineering: route competition features and merged dataset."""
import numpy as np
import pandas as pd


def build_route_competition_features(route_df: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["year", "quarter", "citymarketid_1", "citymarketid_2"]
    for c in group_cols:
        if c not in route_df.columns:
            return pd.DataFrame()
    carrier_col = "carrier_lg" if "carrier_lg" in route_df.columns else None
    if carrier_col is None:
        route_df = route_df.copy()
        route_df["_carrier"] = route_df.groupby(group_cols).ngroup().astype(str)
        carrier_col = "_carrier"
    agg = route_df.groupby(group_cols, dropna=False).agg(
        total_route_passengers=("passengers", "sum"),
        total_route_observations=("passengers", "count"),
        average_fare=("fare", "mean"),
        route_distance=("nsmiles", "mean"),
        average_large_ms=("large_ms", "mean") if "large_ms" in route_df.columns else ("fare", "mean"),
    ).reset_index()
    route_df_join = route_df.copy()
    route_df_join["_weighted_fare"] = route_df_join["fare"] * route_df_join["passengers"]
    w = route_df_join.groupby(group_cols).agg(_sum_wf=("_weighted_fare", "sum"), _sum_p=("passengers", "sum")).reset_index()
    w["weighted_average_fare"] = np.where(w["_sum_p"] > 0, w["_sum_wf"] / w["_sum_p"], np.nan)
    agg = agg.merge(w[group_cols + ["weighted_average_fare"]], on=group_cols, how="left")
    route_df_join["_pass"] = route_df_join["passengers"].fillna(0)
    tot = route_df_join.groupby(group_cols)["_pass"].transform("sum")
    route_df_join["_share"] = np.where(tot > 0, route_df_join["_pass"] / tot, 0)
    hhi_df = route_df_join.groupby(group_cols + [carrier_col]).agg(_share=("_share", "first")).reset_index()
    hhi_df["_share_sq"] = hhi_df["_share"] ** 2
    hhi = hhi_df.groupby(group_cols)["_share_sq"].sum().reset_index().rename(columns={"_share_sq": "hhi"})
    agg = agg.merge(hhi, on=group_cols, how="left")
    agg["effective_competitors"] = np.where(agg["hhi"] > 0, 1.0 / agg["hhi"], np.nan)
    n_carriers = route_df_join.groupby(group_cols)[carrier_col].nunique().reset_index().rename(columns={carrier_col: "number_of_carriers"})
    agg = agg.merge(n_carriers, on=group_cols, how="left")
    largest_share = route_df_join.groupby(group_cols)["_share"].max().reset_index().rename(columns={"_share": "largest_carrier_share"})
    agg = agg.merge(largest_share, on=group_cols, how="left")
    first = route_df.groupby(group_cols).first().reset_index()
    for c in ["city1", "city2", "airport_1", "airport_2"]:
        if c in first.columns:
            agg[c] = first[c].values
    if "hhi" in agg.columns:
        agg["competition_level"] = pd.cut(agg["hhi"], bins=[0, 0.15, 0.25, 2.0], labels=["High", "Medium", "Low"]).astype(str)
    else:
        agg["competition_level"] = "Medium"
    return agg


def merge_market_features(route_agg: pd.DataFrame, market_df: pd.DataFrame) -> pd.DataFrame:
    df = route_agg.copy()
    market_cols = [c for c in ["year", "quarter", "citymarketid", "cur_fare", "cur_passengers", "markets", "cur_yield", "distance", "ly_passengers", "ly_fare", "ly_yield", "ly_distance"] if c in market_df.columns]
    m = market_df[market_cols].copy()
    m = m.rename(columns={"citymarketid": "citymarketid_1", "cur_fare": "origin_cur_fare", "cur_passengers": "origin_cur_passengers", "markets": "origin_markets", "cur_yield": "origin_cur_yield", "distance": "origin_distance", "ly_passengers": "origin_ly_passengers", "ly_fare": "origin_ly_fare", "ly_yield": "origin_ly_yield", "ly_distance": "origin_ly_distance"})
    key = [k for k in ["year", "quarter", "citymarketid_1"] if k in m.columns]
    df = df.merge(m, on=key, how="left")
    m2 = market_df[market_cols].copy()
    m2 = m2.rename(columns={"citymarketid": "citymarketid_2", "cur_fare": "dest_cur_fare", "cur_passengers": "dest_cur_passengers", "markets": "dest_markets", "cur_yield": "dest_cur_yield", "distance": "dest_distance", "ly_passengers": "dest_ly_passengers", "ly_fare": "dest_ly_fare", "ly_yield": "dest_ly_yield", "ly_distance": "dest_ly_distance"})
    key2 = [k for k in ["year", "quarter", "citymarketid_2"] if k in m2.columns]
    df = df.merge(m2, on=key2, how="left")
    return df


def build_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "route_distance" in df.columns:
        df["log_distance"] = np.log1p(df["route_distance"].fillna(0))
    if "total_route_passengers" in df.columns:
        df["log_passengers"] = np.log1p(df["total_route_passengers"].fillna(0))
    if "origin_ly_passengers" in df.columns and "origin_cur_passengers" in df.columns:
        o_ly = df["origin_ly_passengers"].replace(0, np.nan)
        df["origin_passenger_growth"] = (df["origin_cur_passengers"] - df["origin_ly_passengers"]) / o_ly
    if "origin_ly_fare" in df.columns and "origin_cur_fare" in df.columns:
        o_ly = df["origin_ly_fare"].replace(0, np.nan)
        df["origin_fare_growth"] = (df["origin_cur_fare"] - df["origin_ly_fare"]) / o_ly
    if "dest_ly_passengers" in df.columns and "dest_cur_passengers" in df.columns:
        d_ly = df["dest_ly_passengers"].replace(0, np.nan)
        df["dest_passenger_growth"] = (df["dest_cur_passengers"] - df["dest_ly_passengers"]) / d_ly
    if "dest_ly_fare" in df.columns and "dest_cur_fare" in df.columns:
        d_ly = df["dest_ly_fare"].replace(0, np.nan)
        df["dest_fare_growth"] = (df["dest_cur_fare"] - df["dest_ly_fare"]) / d_ly
    return df


def get_modeling_dataset(route_df: pd.DataFrame, market_df: pd.DataFrame) -> pd.DataFrame:
    route_agg = build_route_competition_features(route_df)
    if route_agg.empty:
        return pd.DataFrame()
    return build_derived_features(merge_market_features(route_agg, market_df))

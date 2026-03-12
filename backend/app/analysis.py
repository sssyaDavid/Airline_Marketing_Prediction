"""Competition analysis and summary statistics."""
from typing import Any, Dict, List

import numpy as np
import pandas as pd


def summary_statistics(route_df: pd.DataFrame, modeling_df: pd.DataFrame) -> Dict[str, Any]:
    out = {"total_route_records": int(len(route_df)), "unique_routes": 0, "unique_carriers": 0, "average_fare": None, "average_passengers": None, "missing_summary": {}, "top_routes": [], "top_cities": []}
    if "fare" in route_df.columns:
        out["average_fare"] = float(route_df["fare"].mean())
    if "passengers" in route_df.columns:
        out["average_passengers"] = float(route_df["passengers"].mean())
    if "citymarketid_1" in route_df.columns and "citymarketid_2" in route_df.columns:
        out["unique_routes"] = int(route_df.groupby(["citymarketid_1", "citymarketid_2"]).ngroups)
    if "carrier_lg" in route_df.columns:
        out["unique_carriers"] = int(route_df["carrier_lg"].nunique())
    for col in ["fare", "passengers", "nsmiles", "year", "quarter"]:
        if col in route_df.columns:
            out["missing_summary"][col] = int(route_df[col].isna().sum())
    if "passengers" in route_df.columns and "city1" in route_df.columns and "city2" in route_df.columns:
        r = route_df.copy()
        r["route"] = r["city1"].fillna("") + " – " + r["city2"].fillna("")
        top = r.groupby("route")["passengers"].sum().nlargest(10).reset_index().rename(columns={"passengers": "total_passengers"})
        out["top_routes"] = top.to_dict("records")
    if "city1" in route_df.columns:
        c1 = route_df["city1"].value_counts().head(10).reset_index()
        c1.columns = ["city", "count"] if len(c1.columns) == 2 else list(c1.columns)
        out["top_cities"] = c1.to_dict("records")
    return out


def fare_by_carriers(modeling_df: pd.DataFrame) -> List[Dict]:
    if "number_of_carriers" not in modeling_df.columns or "average_fare" not in modeling_df.columns:
        return []
    g = modeling_df.groupby("number_of_carriers", dropna=False)["average_fare"].agg(["mean", "count"]).reset_index()
    g.columns = ["number_of_carriers", "average_fare", "count"]
    return g.to_dict("records")


def fare_by_hhi_bucket(modeling_df: pd.DataFrame, bins: int = 5) -> List[Dict]:
    if "hhi" not in modeling_df.columns or "average_fare" not in modeling_df.columns:
        return []
    df = modeling_df.dropna(subset=["hhi", "average_fare"]).copy()
    if df.empty or len(df) < bins:
        return []
    df["hhi_bucket"] = pd.qcut(df["hhi"], q=min(bins, len(df)), duplicates="drop")
    g = df.groupby("hhi_bucket", observed=True)["average_fare"].mean().reset_index()
    g["hhi_bucket"] = g["hhi_bucket"].astype(str)
    return g.to_dict("records")


def hhi_vs_fare_scatter(modeling_df: pd.DataFrame, sample_size: int = 2000) -> List[Dict]:
    need = ["hhi", "average_fare"]
    if not all(c in modeling_df.columns for c in need):
        return []
    extra = [c for c in ["total_route_passengers", "number_of_carriers"] if c in modeling_df.columns]
    df = modeling_df[need + extra].dropna(subset=need)
    if "city1" in modeling_df.columns and "city2" in modeling_df.columns:
        df = df.assign(route=modeling_df.loc[df.index, "city1"].fillna("") + " – " + modeling_df.loc[df.index, "city2"].fillna(""))
    if len(df) > sample_size:
        df = df.sample(n=sample_size, random_state=42)
    return df.to_dict("records")


def quarterly_trends(modeling_df: pd.DataFrame) -> List[Dict]:
    if "year" not in modeling_df.columns or "quarter" not in modeling_df.columns:
        return []
    agg = {"average_fare": "mean"}
    if "hhi" in modeling_df.columns:
        agg["hhi"] = "mean"
    if "number_of_carriers" in modeling_df.columns:
        agg["number_of_carriers"] = "mean"
    agg = {k: v for k, v in agg.items() if k in modeling_df.columns}
    if not agg:
        return []
    g = modeling_df.groupby(["year", "quarter"]).agg(agg).reset_index()
    g["period"] = g["year"].astype(str) + "-Q" + g["quarter"].astype(str)
    return g.to_dict("records")


def top_routes(modeling_df: pd.DataFrame, by: str = "expensive", n: int = 10) -> List[Dict]:
    if "city1" not in modeling_df.columns or "city2" not in modeling_df.columns:
        return []
    df = modeling_df.copy()
    df["route"] = df["city1"].fillna("") + " – " + df["city2"].fillna("")
    cols = [c for c in ["route", "average_fare", "hhi", "number_of_carriers", "total_route_passengers"] if c in df.columns]
    if by == "expensive":
        return df.nlargest(n, "average_fare")[cols].to_dict("records")
    return df.nlargest(n, "total_route_passengers")[cols].to_dict("records")


def most_concentrated_markets(modeling_df: pd.DataFrame, n: int = 10) -> List[Dict]:
    if "hhi" not in modeling_df.columns:
        return []
    df = modeling_df.copy()
    if "route" not in df.columns and "city1" in df.columns:
        df["route"] = df["city1"].fillna("") + " – " + df["city2"].fillna("")
    cols = [c for c in ["route", "hhi", "number_of_carriers", "average_fare", "total_route_passengers"] if c in df.columns]
    return df.nlargest(n, "hhi")[cols].to_dict("records")


def competition_level_distribution(modeling_df: pd.DataFrame) -> List[Dict]:
    if "competition_level" not in modeling_df.columns:
        return []
    g = modeling_df["competition_level"].value_counts().reset_index()
    g.columns = ["competition_level", "count"]
    return g.to_dict("records")


def correlation_matrix(modeling_df: pd.DataFrame) -> Dict[str, Any]:
    numeric = modeling_df.select_dtypes(include=[np.number])
    cols = [c for c in ["average_fare", "weighted_average_fare", "hhi", "number_of_carriers", "effective_competitors", "total_route_passengers", "route_distance", "largest_carrier_share", "year", "quarter", "origin_cur_fare", "origin_cur_passengers", "dest_cur_fare", "dest_cur_passengers"] if c in numeric.columns][:12]
    if not cols:
        cols = numeric.columns.tolist()[:12]
    sub = numeric[cols].dropna(how="all")
    if len(sub) < 2:
        return {"columns": [], "matrix": [], "pairs": []}
    corr = sub.corr()
    return {"columns": list(corr.columns), "matrix": corr.values.tolist(), "pairs": [{"x": c1, "y": c2, "value": round(float(corr.loc[c1, c2]), 4)} for c1 in corr.columns for c2 in corr.columns]}


def competition_insights(modeling_df: pd.DataFrame) -> List[str]:
    insights = []
    if "hhi" in modeling_df.columns and "average_fare" in modeling_df.columns:
        r = modeling_df["hhi"].corr(modeling_df["average_fare"])
        if not np.isnan(r):
            insights.append(f"Fare and market concentration (HHI) are {'positively' if r > 0 else 'negatively'} correlated (r ≈ {r:.2f}). Markets with higher concentration tend to have higher average fares.")
    if "number_of_carriers" in modeling_df.columns and "average_fare" in modeling_df.columns:
        r = modeling_df["number_of_carriers"].corr(modeling_df["average_fare"])
        if not np.isnan(r):
            insights.append(f"Routes served by more carriers generally show {'lower' if r < 0 else 'higher'} ticket prices (r ≈ {r:.2f}).")
    if "competition_level" in modeling_df.columns and "average_fare" in modeling_df.columns:
        lev = modeling_df.groupby("competition_level")["average_fare"].mean()
        if "Low" in lev.index and "High" in lev.index:
            insights.append("Highly concentrated (Low competition) markets have higher average fares than highly competitive (High) markets.")
    insights.append("HHI measures market concentration: higher HHI means fewer effective competitors.")
    insights.append("Effective competitors = 1/HHI approximates the number of equal-sized competitors.")
    return insights[:5]

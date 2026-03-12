"""FastAPI app: data loading, analysis, regression, ML, predict."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import analysis, modeling
from .data_loader import get_cleaned_data
from .feature_engineering import build_route_competition_features, get_modeling_dataset
from .schemas import PredictRequest

# Base path: stat5243/midterm (where table1.csv, table2.csv live)
BASE_PATH = str(Path(__file__).resolve().parent.parent.parent)
MODEL_DIR = os.path.join(Path(__file__).resolve().parent.parent, "models")

route_df: pd.DataFrame = pd.DataFrame()
market_df: pd.DataFrame = pd.DataFrame()
modeling_df: pd.DataFrame = pd.DataFrame()
route_agg: pd.DataFrame = pd.DataFrame()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global route_df, market_df, modeling_df, route_agg
    try:
        route_df, market_df = get_cleaned_data(BASE_PATH)
        route_agg = build_route_competition_features(route_df)
        modeling_df = get_modeling_dataset(route_df, market_df)
        if not modeling_df.empty:
            modeling.train_and_compare_models(modeling_df, MODEL_DIR)
    except Exception as e:
        print("Startup warning:", e)
    yield
    # shutdown if needed
    pass


app = FastAPI(title="Airfare Competition & Prediction API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/summary")
def summary():
    if route_df.empty or modeling_df.empty:
        raise HTTPException(status_code=503, detail="Data not loaded")
    return analysis.summary_statistics(route_df, modeling_df)


@app.get("/api/sample-data")
def sample_data(limit: int = 20):
    if modeling_df.empty:
        raise HTTPException(status_code=503, detail="Data not loaded")
    return modeling_df.head(limit).fillna(0).to_dict("records")


# Competition analysis
@app.get("/api/competition-analysis/summary")
def competition_summary():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    avg_fare = float(modeling_df["average_fare"].mean())
    avg_hhi = float(modeling_df["hhi"].mean()) if "hhi" in modeling_df.columns else None
    avg_carriers = float(modeling_df["number_of_carriers"].mean()) if "number_of_carriers" in modeling_df.columns else None
    high = modeling_df[modeling_df["competition_level"] == "Low"]["average_fare"].mean() if "competition_level" in modeling_df.columns else None
    low = modeling_df[modeling_df["competition_level"] == "High"]["average_fare"].mean() if "competition_level" in modeling_df.columns else None
    pct_high = 100 * (modeling_df["competition_level"] == "High").mean() if "competition_level" in modeling_df.columns else None
    return {"average_fare": avg_fare, "average_hhi": avg_hhi, "average_number_of_carriers": avg_carriers, "avg_fare_high_concentration": high, "avg_fare_low_concentration": low, "pct_highly_competitive": pct_high}


@app.get("/api/competition-analysis/fare-by-carriers")
def fare_by_carriers():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.fare_by_carriers(modeling_df)


@app.get("/api/competition-analysis/hhi-vs-fare")
def hhi_vs_fare(sample_size: int = 2000):
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.hhi_vs_fare_scatter(modeling_df, sample_size)


@app.get("/api/competition-analysis/fare-by-hhi-bucket")
def fare_by_hhi_bucket(bins: int = 5):
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.fare_by_hhi_bucket(modeling_df, bins)


@app.get("/api/competition-analysis/trends")
def trends():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.quarterly_trends(modeling_df)


@app.get("/api/competition-analysis/top-routes")
def top_routes(by: str = "expensive", n: int = 10):
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.top_routes(modeling_df, by=by, n=n)


@app.get("/api/competition-analysis/competition-level-distribution")
def competition_level_distribution():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.competition_level_distribution(modeling_df)


@app.get("/api/competition-analysis/correlation-matrix")
def correlation_matrix():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.correlation_matrix(modeling_df)


@app.get("/api/competition-analysis/insights")
def insights():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return analysis.competition_insights(modeling_df)


# Regression & ML
@app.get("/api/regression-results")
def regression_results():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    return modeling.run_ols(modeling_df)


@app.get("/api/model-performance")
def model_performance():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    out = modeling.train_and_compare_models(modeling_df, MODEL_DIR)
    if "error" in out:
        raise HTTPException(503, out["error"])
    return {"performance": out["performance"], "best_model": out["best_model"], "feature_names": out.get("feature_names", [])}


@app.get("/api/feature-importance")
def feature_importance():
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    out = modeling.train_and_compare_models(modeling_df, MODEL_DIR)
    return out.get("feature_importance", [])


@app.post("/api/predict")
def predict(body: PredictRequest):
    if modeling_df.empty:
        raise HTTPException(503, "Data not loaded")
    kwargs = body.model_dump(by_alias=True)
    if "nsmiles" in kwargs:
        kwargs["route_distance"] = kwargs.pop("nsmiles", None)
    return modeling.predict_fare(MODEL_DIR, modeling_df, **kwargs)

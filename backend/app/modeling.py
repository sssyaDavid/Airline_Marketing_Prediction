"""OLS regression and ML models: train, evaluate, save best model."""
import os
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler

import statsmodels.api as sm

try:
    import xgboost as xgb
    HAS_XGB = True
except ImportError:
    HAS_XGB = False


FEATURE_COLS = [
    "route_distance", "total_route_passengers", "number_of_carriers", "hhi",
    "effective_competitors", "largest_carrier_share", "average_large_ms",
    "origin_cur_fare", "origin_cur_passengers", "origin_markets",
    "dest_cur_fare", "dest_cur_passengers", "dest_markets",
    "quarter", "year", "log_distance", "log_passengers",
]
TARGET = "average_fare"


def _get_feature_matrix(df: pd.DataFrame) -> tuple:
    use = [c for c in FEATURE_COLS if c in df.columns]
    X = df[use].copy()
    for c in X.columns:
        X[c] = pd.to_numeric(X[c], errors="coerce")
    X = X.fillna(X.median())
    y = df[TARGET].copy() if TARGET in df.columns else None
    return X, y, use


def run_ols(df: pd.DataFrame) -> Dict[str, Any]:
    X, y, use = _get_feature_matrix(df)
    if y is None or len(X) < 10:
        return {"error": "Insufficient data for OLS"}
    X_const = sm.add_constant(X)
    model = sm.OLS(y, X_const.astype(float)).fit()
    coef_list = []
    for name in ["const"] + use:
        if name in model.params.index:
            coef_list.append({
                "variable": name,
                "coefficient": round(float(model.params[name]), 6),
                "pvalue": round(float(model.pvalues[name]), 6),
                "conf_low": round(float(model.conf_int().loc[name, 0]), 6),
                "conf_high": round(float(model.conf_int().loc[name, 1]), 6),
            })
    return {
        "r_squared": round(float(model.rsquared), 6),
        "adj_r_squared": round(float(model.rsquared_adj), 6),
        "coefficients": coef_list,
        "summary": model.summary().as_text() if hasattr(model, "summary") else "",
    }


def _eval_model(model, X_test, y_test) -> Dict[str, float]:
    pred = model.predict(X_test)
    return {
        "rmse": float(np.sqrt(mean_squared_error(y_test, pred))),
        "mae": float(mean_absolute_error(y_test, pred)),
        "r2": float(r2_score(y_test, pred)),
    }


def train_and_compare_models(df: pd.DataFrame, model_dir: Optional[str] = None) -> Dict[str, Any]:
    X, y, use = _get_feature_matrix(df)
    if y is None or len(X) < 20:
        return {"error": "Insufficient data for ML", "performance": [], "best_model": None, "feature_importance": []}
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    results = []
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42, max_depth=12),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, random_state=42, max_depth=5),
    }
    if HAS_XGB:
        models["XGBoost"] = xgb.XGBRegressor(n_estimators=100, random_state=42, max_depth=6)
    best_name = None
    best_r2 = -np.inf
    best_model = None
    best_scaler = None
    for name, est in models.items():
        est.fit(X_train, y_train)
        metrics = _eval_model(est, X_test, y_test)
        results.append({"model": name, **metrics})
        if metrics["r2"] > best_r2:
            best_r2 = metrics["r2"]
            best_name = name
            best_model = est
            best_scaler = scaler
    # Feature importance from best tree model
    fi = []
    if best_model is not None and hasattr(best_model, "feature_importances_"):
        fi = [{"feature": f, "importance": float(imp)} for f, imp in zip(use, best_model.feature_importances_)]
        fi.sort(key=lambda x: -x["importance"])
    elif best_model is not None and hasattr(best_model, "coef_"):
        fi = [{"feature": f, "importance": float(abs(c))} for f, c in zip(use, best_model.coef_)]
        fi.sort(key=lambda x: -x["importance"])
    if model_dir:
        Path(model_dir).mkdir(parents=True, exist_ok=True)
        with open(os.path.join(model_dir, "best_model.pkl"), "wb") as f:
            pickle.dump({"model": best_model, "scaler": best_scaler, "features": use, "target": TARGET}, f)
    return {
        "performance": results,
        "best_model": best_name,
        "feature_importance": fi,
        "feature_names": use,
    }


def load_saved_model(model_dir: str) -> Optional[Dict]:
    path = os.path.join(model_dir, "best_model.pkl")
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


def predict_fare(
    model_dir: str,
    modeling_df: pd.DataFrame,
    year: Optional[float] = None,
    quarter: Optional[float] = None,
    route_distance: Optional[float] = None,
    passengers: Optional[float] = None,
    number_of_carriers: Optional[float] = None,
    hhi: Optional[float] = None,
    effective_competitors: Optional[float] = None,
    origin_cur_fare: Optional[float] = None,
    origin_cur_passengers: Optional[float] = None,
    origin_markets: Optional[float] = None,
    dest_cur_fare: Optional[float] = None,
    dest_cur_passengers: Optional[float] = None,
    dest_markets: Optional[float] = None,
) -> Dict[str, Any]:
    saved = load_saved_model(model_dir)
    if saved is None:
        return {"error": "No trained model found", "predicted_fare": None, "model_used": None, "input_echo": {}}
    model = saved["model"]
    scaler = saved["scaler"]
    features = saved["features"]
    med = modeling_df[features].median()
    input_echo = {}
    row = {}
    for f in features:
        val = None
        if f == "year":
            val = year
        elif f == "quarter":
            val = quarter
        elif f == "route_distance":
            val = route_distance
        elif f in ("total_route_passengers", "passengers"):
            val = passengers
        elif f == "number_of_carriers":
            val = number_of_carriers
        elif f == "hhi":
            val = hhi
        elif f == "effective_competitors":
            val = effective_competitors
        elif f == "origin_cur_fare":
            val = origin_cur_fare
        elif f == "origin_cur_passengers":
            val = origin_cur_passengers
        elif f == "origin_markets":
            val = origin_markets
        elif f == "dest_cur_fare":
            val = dest_cur_fare
        elif f == "dest_cur_passengers":
            val = dest_cur_passengers
        elif f == "dest_markets":
            val = dest_markets
        elif f == "log_distance" and route_distance is not None:
            val = np.log1p(route_distance)
        elif f == "log_passengers" and passengers is not None:
            val = np.log1p(passengers)
        if val is None or (isinstance(val, float) and np.isnan(val)):
            val = med.get(f, 0)
        row[f] = float(val) if not pd.isna(val) else float(med.get(f, 0))
        input_echo[f] = row[f]
    X = pd.DataFrame([row])[features]
    X_scaled = scaler.transform(X)
    pred = float(model.predict(X_scaled)[0])
    return {"predicted_fare": round(pred, 2), "model_used": "best saved model", "input_echo": input_echo}

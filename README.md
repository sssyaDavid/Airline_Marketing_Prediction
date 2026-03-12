# Airfare Competition & Prediction

How airline market competition affects ticket prices, with machine learning for airfare prediction.

## Tech Stack

- **Backend**: Python, FastAPI, pandas, scikit-learn, statsmodels, xgboost, uvicorn
- **Frontend**: React, Vite, Tailwind CSS, Recharts, Framer Motion, Axios

## Data

Two CSV files in the project root (with or without spaces in filenames):

- **table1.csv**: City-market quarterly aggregates (citymarketid, city, markets, cur_passengers, cur_fare, etc.)
- **table2.csv**: Route/airport/carrier-level data (citymarketid_1, citymarketid_2, city1, city2, nsmiles, passengers, fare, carrier_lg, etc.)

The backend detects which file is the route table and which is the market table by column names.

## Setup & Run

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On startup, the backend looks for `table1.csv` and `table2.csv` in the **parent directory** of `backend` (i.e. the project root).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The frontend proxies `/api` to `http://127.0.0.1:8000`.

## API Overview

- `GET /api/health` — Health check
- `GET /api/summary` — Data summary
- `GET /api/sample-data` — Sample records
- `GET /api/competition-analysis/summary` — Competition analysis summary
- `GET /api/competition-analysis/fare-by-carriers` — Average fare by number of carriers
- `GET /api/competition-analysis/hhi-vs-fare` — HHI vs fare scatter data
- `GET /api/competition-analysis/fare-by-hhi-bucket` — Average fare by HHI bucket
- `GET /api/competition-analysis/trends` — Quarterly trends
- `GET /api/competition-analysis/top-routes` — Most expensive / busiest routes
- `GET /api/competition-analysis/competition-level-distribution` — Competition level distribution
- `GET /api/competition-analysis/correlation-matrix` — Correlation matrix
- `GET /api/competition-analysis/insights` — Text insights
- `GET /api/regression-results` — OLS regression results
- `GET /api/model-performance` — Model performance metrics
- `GET /api/feature-importance` — Feature importance
- `POST /api/predict` — Predict fare (JSON body)

## Pages

1. **Overview** — Data summary, key metrics, sample table
2. **Competition Analysis** — Summary cards, fare by carriers/HHI, HHI vs fare scatter, quarterly trends, top routes, competition distribution, insights
3. **Regression Insights** — OLS coefficients, p-values, confidence intervals
4. **ML Prediction** — Form to call `/api/predict` and display predicted fare
5. **Model Performance** — Model comparison (RMSE, MAE, R²), feature importance chart

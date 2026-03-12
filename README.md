# Airfare Competition & Prediction

航空市场竞争如何影响机票价格，并使用机器学习预测机票价格。

## 技术栈

- **后端**: Python, FastAPI, pandas, scikit-learn, statsmodels, xgboost, uvicorn
- **前端**: React, Vite, Tailwind CSS, Recharts, Framer Motion, Axios

## 数据说明

项目目录下两个 CSV（可含空格或无空格命名均可）：

- **table1.csv**：城市市场层面季度汇总（citymarketid, city, markets, cur_passengers, cur_fare 等）
- **table2.csv**：航线/机场/航空公司层面（citymarketid_1, citymarketid_2, city1, city2, nsmiles, passengers, fare, carrier_lg 等）

后端会按列名自动识别哪个是 route 表、哪个是 market 表。

## 安装与运行

### 后端

```bash
cd stat5243/midterm/backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

后端启动时会从 **上一级目录**（即 `stat5243/midterm`）查找 `table1.csv` 和 `table2.csv`。

### 前端

```bash
cd stat5243/midterm/frontend
npm install
npm run dev
```

浏览器打开 http://localhost:5173。前端通过 Vite 代理将 `/api` 请求转发到 `http://127.0.0.1:8000`。

## API 简介

- `GET /api/health` — 健康检查
- `GET /api/summary` — 数据总览
- `GET /api/sample-data` — 样本数据
- `GET /api/competition-analysis/summary` — 竞争分析摘要
- `GET /api/competition-analysis/fare-by-carriers` — 按承运人数量的平均票价
- `GET /api/competition-analysis/hhi-vs-fare` — HHI 与票价散点
- `GET /api/competition-analysis/fare-by-hhi-bucket` — 按 HHI 分桶平均票价
- `GET /api/competition-analysis/trends` — 季度趋势
- `GET /api/competition-analysis/top-routes` — 最贵/最忙航线
- `GET /api/competition-analysis/competition-level-distribution` — 竞争程度分布
- `GET /api/competition-analysis/correlation-matrix` — 相关系数矩阵
- `GET /api/competition-analysis/insights` — 文字结论
- `GET /api/regression-results` — OLS 回归结果
- `GET /api/model-performance` — 模型表现
- `GET /api/feature-importance` — 特征重要性
- `POST /api/predict` — 预测票价（JSON body）

## 项目页面

1. **Overview** — 数据总览、摘要指标、样本表
2. **Competition Analysis** — 竞争分析核心页：摘要卡片、按承运人数/HHI 的票价图、HHI vs 票价散点、季度趋势、最贵/最忙航线、竞争程度分布、文字结论
3. **Regression Insights** — OLS 系数、p 值、置信区间
4. **ML Prediction** — 输入表单调用 `/api/predict` 得到预测票价
5. **Model Performance** — 模型对比（RMSE/MAE/R²）、特征重要性图

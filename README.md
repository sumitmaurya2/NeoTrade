# 📈 NeoTrade — Mini Financial Data Platform

### Jarnox Internship Assessment Project

A full-stack financial intelligence platform featuring mock NSE stock data, a FastAPI REST backend, and a sleek real-time dashboard.

---

## 🗂 Project Structure

```
finplatform/
├── data/
│   ├── generate_data.py   # Part 1 — Data generation & transformation
│   ├── stocks.csv         # Generated dataset (2860 rows, 10 symbols)
│   └── companies.json     # Company metadata
├── backend/
│   ├── main.py            # Part 2 — FastAPI REST API (7 endpoints)
│   └── requirements.txt
├── frontend/
│   └── index.html         # Part 3 — Visualization dashboard
├── Dockerfile             # Part 4 — Docker support
├── docker-compose.yml     # One-command deployment
└── README.md
```

---

## ⚙️ Quick Start

### Option A — Local

```bash
# 1. Install dependencies
pip install -r backend/requirements.txt

# 2. Generate dataset
python data/generate_data.py

# 3. Start API (from project root)
uvicorn backend.main:app --reload --port 8000

# 4. Open dashboard
open frontend/index.html
# (or serve with: python -m http.server 3000 --directory frontend)
```

### Option B — Docker Compose

```bash
docker compose up --build
# API  → http://localhost:8000
# UI   → http://localhost:3000
```

---

## 📡 API Endpoints

| Method | Endpoint                                    | Description                              |
| ------ | ------------------------------------------- | ---------------------------------------- |
| GET    | `/`                                         | Health check                             |
| GET    | `/companies`                                | All companies with latest price & change |
| GET    | `/data/{symbol}?days=30`                    | OHLCV + metrics for last N days          |
| GET    | `/summary/{symbol}`                         | 52W high/low, avg close, best/worst day  |
| GET    | `/compare?symbol1=INFY&symbol2=TCS&days=30` | Normalised comparison + correlation      |
| GET    | `/top-movers`                               | Top 3 gainers and losers                 |
| GET    | `/sector-heatmap`                           | Avg return & sentiment by sector         |

---

## 🧩 Part 1 — Data Engineering

**Symbols:** RELIANCE, TCS, INFY, HDFCBANK, ICICIBANK, WIPRO, SBIN, TATAMOTORS, MARUTI, SUNPHARMA

**Transformations applied:**

- OHLCV simulation using Geometric Brownian Motion (realistic price paths)
- Intentional missing values injected → filled with rolling median
- Date parsing and formatting standardised to `YYYY-MM-DD`

**Required metrics:**
| Metric | Formula |
|--------|---------|
| Daily Return | `(CLOSE - OPEN) / OPEN × 100` |
| 7-day MA | Rolling 7-period mean of CLOSE |
| 30-day MA | Rolling 30-period mean of CLOSE |
| 52-week High | Rolling 252-period max of CLOSE |
| 52-week Low | Rolling 252-period min of CLOSE |

**Custom metrics (creativity):**
| Metric | Description |
|--------|-------------|
| **Volatility Score** (0–100) | Normalised 20-day rolling std of daily returns |
| **Sentiment Index** (0–100) | Composite of price vs MA7 (×3), volume trend, daily return momentum |

---

## 🎨 Part 3 — Dashboard Features

- **Ticker tape** — live scrolling price feed for all 10 symbols
- **Sidebar** — search + sector filter, sorted by performance
- **Stock detail** — header with live price, change %, sector
- **Chart views** — Price (with MA7/MA30 overlays), Volume (green/red bars), Custom Metrics
- **Time ranges** — 7D / 1M / 3M / 6M / 1Y
- **KPI cards** — 52W high/low, avg close, volatility score, sentiment, best day
- **Sentiment bar** — visual bullish/bearish indicator
- **Compare tool** — normalised performance chart + daily return correlation
- **Top Gainers/Losers** — always visible at the bottom

---

## 🏗 Tech Stack

| Layer    | Technology                         |
| -------- | ---------------------------------- |
| Data     | Python · Pandas · NumPy            |
| Backend  | FastAPI · Uvicorn                  |
| Frontend | Vanilla JS · Chart.js 4            |
| Fonts    | Syne (display) · Space Mono (data) |
| DevOps   | Docker · Docker Compose            |

---

## 💡 Creativity Highlights

1. **Geometric Brownian Motion** for realistic price simulation (same model used in Black-Scholes options pricing)
2. **Volatility Score** — normalised cross-stock volatility allows fair comparison across companies at very different price levels
3. **Sentiment Index** — three-signal composite mimics a simplified quant sentiment model
4. **Correlation analysis** in `/compare` endpoint — quantifies how closely two stocks move together, useful for portfolio diversification
5. **Sector Heatmap API** — aggregates return/sentiment by sector for macro-level insights

---

## 📊 Evaluation Criteria Coverage

| Category                  | Implementation                                                       |
| ------------------------- | -------------------------------------------------------------------- |
| Python & Data Handling ✅ | GBM simulation, Pandas transforms, missing value handling, 5 metrics |
| API Design & Logic ✅     | 7 REST endpoints, Swagger docs, CORS, proper HTTP status codes       |
| Creativity ✅             | Volatility score, sentiment index, sector heatmap, correlation       |
| Visualization & UI ✅     | Multi-chart dashboard, ticker, compare tool, sector filters          |
| Documentation ✅          | This README + inline docstrings + FastAPI auto-docs                  |
| Bonus — Docker ✅         | Dockerfile + docker-compose.yml                                      |

---

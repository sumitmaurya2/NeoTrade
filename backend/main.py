"""
Part 2 — Backend API Development
FastAPI REST API for the Mini Financial Data Platform
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import json, os
from typing import Optional

# ── Bootstrap ─────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "..", "data")

app = FastAPI(
    title="📈 Mini Financial Data Platform",
    description=(
        "NSE Stock Market API — provides historical data, summary stats, "
        "correlation analysis, and a mock sentiment index for 10 major Indian equities."
    ),
    version="1.0.0",
    contact={"name": "Jarnox Internship Assessment"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Data loading (singleton in-memory store) ──────────────────────────────────
def load_data():
    csv_path  = os.path.join(DATA_DIR, "stocks.csv")
    meta_path = os.path.join(DATA_DIR, "companies.json")

    df = pd.read_csv(csv_path, parse_dates=["date"])
    df.sort_values(["symbol", "date"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    with open(meta_path) as f:
        meta = json.load(f)

    return df, meta


DF, META = load_data()


def get_symbol_df(symbol: str) -> pd.DataFrame:
    symbol = symbol.upper()
    sub = DF[DF["symbol"] == symbol].copy()
    if sub.empty:
        raise HTTPException(status_code=404, detail=f"Symbol '{symbol}' not found.")
    return sub


# ══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Mini Financial Data Platform is running 🚀"}


# ── 1. GET /companies ─────────────────────────────────────────────────────────
@app.get("/companies", tags=["Market Data"])
def get_companies():
    """Returns a list of all available companies with metadata and latest price."""
    result = []
    for symbol, info in META.items():
        sub      = get_symbol_df(symbol)
        latest   = sub.iloc[-1]
        prev     = sub.iloc[-2]
        chg_pct  = round((latest["close"] - prev["close"]) / prev["close"] * 100, 2)

        result.append({
            "symbol":       symbol,
            "name":         info["name"],
            "sector":       info["sector"],
            "latest_close": round(float(latest["close"]), 2),
            "change_pct":   chg_pct,
            "week52_high":  round(float(latest["week52_high"]), 2),
            "week52_low":   round(float(latest["week52_low"]), 2),
            "sentiment":    round(float(latest["sentiment_index"]), 1),
            "volatility":   round(float(latest["volatility_score"]), 1),
        })

    # Sort by market performance (descending change)
    result.sort(key=lambda x: x["change_pct"], reverse=True)
    return {"count": len(result), "companies": result}


# ── 2. GET /data/{symbol} ─────────────────────────────────────────────────────
@app.get("/data/{symbol}", tags=["Market Data"])
def get_stock_data(
    symbol: str,
    days: int = Query(30, ge=7, le=365, description="Number of trading days to return"),
):
    """Returns last N days of OHLCV data with computed metrics for a given symbol."""
    sub = get_symbol_df(symbol).tail(days).copy()
    sub["date"] = sub["date"].dt.strftime("%Y-%m-%d")
    records = sub[[
        "date", "open", "high", "low", "close", "volume",
        "daily_return", "ma_7", "ma_30",
        "week52_high", "week52_low",
        "volatility_score", "sentiment_index",
    ]].to_dict(orient="records")
    return {"symbol": symbol.upper(), "days": days, "data": records}


# ── 3. GET /summary/{symbol} ─────────────────────────────────────────────────
@app.get("/summary/{symbol}", tags=["Market Data"])
def get_summary(symbol: str):
    """Returns 52-week high, low, average close, and custom analytics."""
    sub    = get_symbol_df(symbol)
    latest = sub.iloc[-1]
    last30 = sub.tail(30)

    # Top gainers / losers within the 30-day window
    best_day  = sub.loc[sub["daily_return"].idxmax()]
    worst_day = sub.loc[sub["daily_return"].idxmin()]

    return {
        "symbol":           symbol.upper(),
        "name":             META[symbol.upper()]["name"],
        "sector":           META[symbol.upper()]["sector"],
        "week52_high":      round(float(latest["week52_high"]), 2),
        "week52_low":       round(float(latest["week52_low"]), 2),
        "avg_close_all":    round(float(sub["close"].mean()), 2),
        "avg_close_30d":    round(float(last30["close"].mean()), 2),
        "latest_close":     round(float(latest["close"]), 2),
        "latest_sentiment": round(float(latest["sentiment_index"]), 1),
        "avg_volatility":   round(float(sub["volatility_score"].mean()), 1),
        "best_day": {
            "date":   str(best_day["date"])[:10],
            "return": round(float(best_day["daily_return"]), 4),
        },
        "worst_day": {
            "date":   str(worst_day["date"])[:10],
            "return": round(float(worst_day["daily_return"]), 4),
        },
        "total_trading_days": int(len(sub)),
    }


# ── 4. GET /compare ───────────────────────────────────────────────────────────
@app.get("/compare", tags=["Market Data"])
def compare_stocks(
    symbol1: str = Query(..., description="First stock symbol e.g. INFY"),
    symbol2: str = Query(..., description="Second stock symbol e.g. TCS"),
    days: int    = Query(30, ge=7, le=365),
):
    """
    Compare two stocks: normalised performance, correlation of daily returns,
    and side-by-side summary stats.
    """
    df1 = get_symbol_df(symbol1).tail(days).copy()
    df2 = get_symbol_df(symbol2).tail(days).copy()

    # Align on common dates
    merged = pd.merge(
        df1[["date", "close", "daily_return", "volume"]],
        df2[["date", "close", "daily_return", "volume"]],
        on="date", suffixes=("_1", "_2"),
    )

    # Normalised price (base = 100)
    base1   = merged["close_1"].iloc[0]
    base2   = merged["close_2"].iloc[0]
    merged["norm_1"] = (merged["close_1"] / base1 * 100).round(2)
    merged["norm_2"] = (merged["close_2"] / base2 * 100).round(2)

    correlation = round(float(merged["daily_return_1"].corr(merged["daily_return_2"])), 4)

    s1, s2 = symbol1.upper(), symbol2.upper()

    return {
        "symbol1":    s1,
        "symbol2":    s2,
        "days":       days,
        "correlation_daily_returns": correlation,
        "interpretation": (
            "Highly correlated" if abs(correlation) > 0.7 else
            "Moderately correlated" if abs(correlation) > 0.4 else
            "Weakly correlated"
        ),
        "performance": {
            s1: {
                "total_return_pct":  round(float((merged["close_1"].iloc[-1] / base1 - 1) * 100), 2),
                "avg_daily_return":  round(float(merged["daily_return_1"].mean()), 4),
                "avg_volume":        int(merged["volume_1"].mean()),
                "latest_close":      round(float(merged["close_1"].iloc[-1]), 2),
            },
            s2: {
                "total_return_pct":  round(float((merged["close_2"].iloc[-1] / base2 - 1) * 100), 2),
                "avg_daily_return":  round(float(merged["daily_return_2"].mean()), 4),
                "avg_volume":        int(merged["volume_2"].mean()),
                "latest_close":      round(float(merged["close_2"].iloc[-1]), 2),
            },
        },
        "chart_data": merged[["date", "norm_1", "norm_2"]].assign(
            date=lambda x: x["date"].dt.strftime("%Y-%m-%d")
        ).to_dict(orient="records"),
    }


# ── 5. GET /top-movers ────────────────────────────────────────────────────────
@app.get("/top-movers", tags=["Market Data"])
def top_movers():
    """Returns top 3 gainers and top 3 losers based on latest daily return."""
    rows = []
    for symbol in META:
        sub    = get_symbol_df(symbol)
        latest = sub.iloc[-1]
        rows.append({
            "symbol":      symbol,
            "name":        META[symbol]["name"],
            "daily_return": round(float(latest["daily_return"]), 4),
            "close":        round(float(latest["close"]), 2),
            "sentiment":    round(float(latest["sentiment_index"]), 1),
        })

    rows.sort(key=lambda x: x["daily_return"], reverse=True)
    return {
        "gainers": rows[:3],
        "losers":  rows[-3:][::-1],
    }


# ── 6. GET /sector-heatmap ────────────────────────────────────────────────────
@app.get("/sector-heatmap", tags=["Analytics"])
def sector_heatmap():
    """Average 30-day return and sentiment by sector."""
    result = {}
    for symbol, info in META.items():
        sub     = get_symbol_df(symbol).tail(30)
        sector  = info["sector"]
        if sector not in result:
            result[sector] = {"returns": [], "sentiments": [], "symbols": []}
        result[sector]["returns"].append(float(sub["daily_return"].mean()))
        result[sector]["sentiments"].append(float(sub["sentiment_index"].mean()))
        result[sector]["symbols"].append(symbol)

    output = {}
    for sector, vals in result.items():
        output[sector] = {
            "avg_daily_return": round(np.mean(vals["returns"]), 4),
            "avg_sentiment":    round(np.mean(vals["sentiments"]), 1),
            "symbols":          vals["symbols"],
        }

    return output

"""
Part 1 — Data Collection & Preparation
Generates realistic NSE-style mock stock data with all required metrics.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json, os

# ── Company universe ──────────────────────────────────────────────────────────
COMPANIES = {
    "RELIANCE": {"name": "Reliance Industries Ltd",    "sector": "Energy",      "base": 2800},
    "TCS":      {"name": "Tata Consultancy Services",  "sector": "IT",          "base": 3900},
    "INFY":     {"name": "Infosys Ltd",                "sector": "IT",          "base": 1750},
    "HDFCBANK": {"name": "HDFC Bank Ltd",              "sector": "Banking",     "base": 1680},
    "ICICIBANK":{"name": "ICICI Bank Ltd",             "sector": "Banking",     "base": 1200},
    "WIPRO":    {"name": "Wipro Ltd",                  "sector": "IT",          "base": 560},
    "SBIN":     {"name": "State Bank of India",        "sector": "Banking",     "base": 820},
    "TATAMOTORS":{"name":"Tata Motors Ltd",            "sector": "Auto",        "base": 980},
    "MARUTI":   {"name": "Maruti Suzuki India Ltd",    "sector": "Auto",        "base": 12400},
    "SUNPHARMA":{"name": "Sun Pharmaceutical Ind.",    "sector": "Pharma",      "base": 1650},
}

np.random.seed(42)

def simulate_prices(base: float, days: int = 400) -> pd.DataFrame:
    """Geometric Brownian Motion price simulation."""
    mu    = 0.0003          # daily drift
    sigma = 0.018           # daily volatility
    dt    = 1

    log_returns = np.random.normal(mu * dt, sigma * np.sqrt(dt), days)
    price_path  = base * np.exp(np.cumsum(log_returns))

    # OHLC generation
    daily_range = price_path * np.random.uniform(0.005, 0.025, days)
    open_prices  = price_path * np.random.uniform(0.997, 1.003, days)
    close_prices = price_path
    high_prices  = np.maximum(open_prices, close_prices) + daily_range * np.random.uniform(0.3, 1.0, days)
    low_prices   = np.minimum(open_prices, close_prices) - daily_range * np.random.uniform(0.3, 1.0, days)
    volume       = np.random.randint(500_000, 5_000_000, days)

    end_date   = datetime.today()
    dates      = [end_date - timedelta(days=days - i) for i in range(days)]
    trading_days = [d for d in dates if d.weekday() < 5][:days]

    df = pd.DataFrame({
        "date":   trading_days,
        "open":   open_prices[:len(trading_days)].round(2),
        "high":   high_prices[:len(trading_days)].round(2),
        "low":    low_prices[:len(trading_days)].round(2),
        "close":  close_prices[:len(trading_days)].round(2),
        "volume": volume[:len(trading_days)],
    })

    # Introduce intentional missing values to demo cleaning
    mask = np.random.random(len(df)) < 0.02
    df.loc[mask, "volume"] = np.nan

    return df


def add_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add all required calculated metrics."""
    df = df.copy().sort_values("date").reset_index(drop=True)

    # ── Required metrics ──────────────────────────────────────────────────────
    df["daily_return"]   = ((df["close"] - df["open"]) / df["open"] * 100).round(4)
    df["ma_7"]           = df["close"].rolling(7,  min_periods=1).mean().round(2)
    df["ma_30"]          = df["close"].rolling(30, min_periods=1).mean().round(2)
    df["week52_high"]    = df["close"].rolling(252, min_periods=1).max().round(2)
    df["week52_low"]     = df["close"].rolling(252, min_periods=1).min().round(2)

    # ── Custom metric: Volatility Score (0-100) ───────────────────────────────
    # Rolling 20-day std of daily returns, normalised to 0-100
    rolling_vol          = df["daily_return"].rolling(20, min_periods=1).std()
    min_vol, max_vol     = rolling_vol.min(), rolling_vol.max()
    df["volatility_score"] = ((rolling_vol - min_vol) / (max_vol - min_vol + 1e-9) * 100).round(2)

    # ── Custom metric: Mock Sentiment Index ───────────────────────────────────
    # Blend of: price vs MA7, volume trend, daily return direction
    price_vs_ma  = ((df["close"] - df["ma_7"]) / df["ma_7"] * 100).clip(-10, 10)
    vol_trend    = df["volume"].pct_change().fillna(0).clip(-1, 1) * 10
    sentiment    = (50 + price_vs_ma * 3 + vol_trend + df["daily_return"] * 2).clip(0, 100)
    df["sentiment_index"] = sentiment.round(2)

    # ── Clean up ──────────────────────────────────────────────────────────────
    df["volume"] = df["volume"].fillna(df["volume"].median()).astype(int)
    df["date"]   = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    return df


def build_dataset():
    """Build and save dataset for all companies."""
    out_dir = os.path.join(os.path.dirname(__file__))
    all_frames = []

    for symbol, meta in COMPANIES.items():
        raw_df  = simulate_prices(meta["base"])
        full_df = add_metrics(raw_df)
        full_df.insert(0, "symbol", symbol)

        all_frames.append(full_df)
        print(f"  ✓ {symbol:12s}  rows={len(full_df)}  latest_close={full_df['close'].iloc[-1]:.2f}")

    master = pd.concat(all_frames, ignore_index=True)
    master.to_csv(os.path.join(out_dir, "stocks.csv"), index=False)
    print(f"\n✅ Dataset saved → data/stocks.csv  ({len(master)} rows)")

    # Save company metadata as JSON
    with open(os.path.join(out_dir, "companies.json"), "w") as f:
        json.dump(COMPANIES, f, indent=2)
    print("✅ Metadata saved → data/companies.json")

    return master


if __name__ == "__main__":
    print("Generating NSE mock stock dataset …\n")
    build_dataset()

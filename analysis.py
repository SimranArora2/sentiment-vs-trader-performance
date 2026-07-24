"""
Bitcoin Market Sentiment vs. Hyperliquid Trader Performance
============================================================
Primetrade.ai Data Science Assignment

This script merges the Bitcoin Fear/Greed Index with Hyperliquid historical
trader data (joined on calendar date) and explores how trader behavior and
performance vary across market sentiment regimes.

Usage:
    python analysis.py

Inputs (place in ./data/):
    - fear_greed_index.csv   (timestamp, value, classification, date)
    - historical_data.csv    (Account, Coin, Execution Price, Size Tokens,
                               Size USD, Side, Timestamp IST, Start Position,
                               Direction, Closed PnL, Transaction Hash,
                               Order ID, Crossed, Fee, Trade ID, Timestamp)

Outputs:
    - charts/*.png           (5 summary visualizations)
    - merged_dataset.csv      (joined, analysis-ready dataset)
    - console summary tables
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

DATA_DIR = "data"
OUT_DIR = "charts"
SENTIMENT_ORDER = ["Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"]
COLORS = ["#8B0000", "#E74C3C", "#95A5A6", "#27AE60", "#145A32"]


def load_and_merge():
    fg = pd.read_csv(os.path.join(DATA_DIR, "fear_greed_index.csv"))
    hd = pd.read_csv(os.path.join(DATA_DIR, "historical_data.csv"))

    # Parse dates
    hd["dt"] = pd.to_datetime(hd["Timestamp IST"], format="%d-%m-%Y %H:%M")
    hd["date"] = hd["dt"].dt.date
    fg["date"] = pd.to_datetime(fg["date"]).dt.date

    merged = hd.merge(fg[["date", "value", "classification"]], on="date", how="left")
    merged["classification"] = pd.Categorical(
        merged["classification"], categories=SENTIMENT_ORDER, ordered=True
    )
    unmatched = merged["classification"].isnull().sum()
    print(f"Merged dataset: {len(merged):,} rows | {unmatched} unmatched to sentiment")
    return merged.dropna(subset=["classification"])


def summarize(m):
    closed = m[m["Closed PnL"] != 0].copy()
    closed["win"] = closed["Closed PnL"] > 0

    print("\n=== PnL & Win Rate by Sentiment ===")
    perf = m.groupby("classification", observed=True)["Closed PnL"].agg(
        ["count", "sum", "mean"]
    )
    perf["win_rate_%"] = (
        closed.groupby("classification", observed=True)["win"].mean() * 100
    )
    print(perf.round(2))

    print("\n=== Long/Short Positioning by Sentiment ===")
    opens = m[m["Direction"].isin(["Open Long", "Open Short"])]
    bias = (
        pd.crosstab(opens["classification"], opens["Direction"], normalize="index")
        * 100
    )
    print(bias.round(1))

    print("\n=== Risk-Adjusted Return (mean PnL / std dev) ===")
    risk = closed.groupby("classification", observed=True)["Closed PnL"].agg(
        ["mean", "std"]
    )
    risk["ratio"] = risk["mean"] / risk["std"]
    print(risk.round(3))

    return perf, bias, risk


def make_charts(m):
    os.makedirs(OUT_DIR, exist_ok=True)
    plt.rcParams.update(
        {"font.size": 11, "axes.grid": True, "grid.alpha": 0.3, "figure.facecolor": "white"}
    )
    closed = m[m["Closed PnL"] != 0].copy()
    closed["win"] = closed["Closed PnL"] > 0

    # 1. Avg PnL + win rate
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    g = m.groupby("classification", observed=True)["Closed PnL"].mean().reindex(SENTIMENT_ORDER)
    axes[0].bar(SENTIMENT_ORDER, g, color=COLORS)
    axes[0].set_title("Avg PnL per Trade by Market Sentiment")
    axes[0].set_ylabel("Avg Closed PnL (USD)")
    axes[0].tick_params(axis="x", rotation=20)

    wr = closed.groupby("classification", observed=True)["win"].mean().reindex(SENTIMENT_ORDER) * 100
    axes[1].bar(SENTIMENT_ORDER, wr, color=COLORS)
    axes[1].set_title("Win Rate by Market Sentiment")
    axes[1].set_ylabel("Win Rate (%)")
    axes[1].set_ylim(0, 100)
    axes[1].tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/01_pnl_winrate.png", dpi=150)
    plt.close()

    # 2. Long/short bias
    opens = m[m["Direction"].isin(["Open Long", "Open Short"])]
    bias = (
        pd.crosstab(opens["classification"], opens["Direction"], normalize="index")
        .reindex(SENTIMENT_ORDER)
        * 100
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    bias.plot(kind="bar", stacked=True, ax=ax, color=["#2E86C1", "#E74C3C"])
    ax.set_title("Long vs Short Positioning by Market Sentiment")
    ax.set_ylabel("% of New Positions Opened")
    ax.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/02_long_short_bias.png", dpi=150)
    plt.close()

    # 3. Risk-adjusted return
    risk = closed.groupby("classification", observed=True)["Closed PnL"].agg(["std", "mean"]).reindex(SENTIMENT_ORDER)
    risk["ratio"] = risk["mean"] / risk["std"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(SENTIMENT_ORDER, risk["ratio"], color=COLORS)
    ax.set_title("Risk-Adjusted Return by Sentiment (Mean PnL / Std Dev)")
    ax.set_ylabel("Mean PnL / Std Dev")
    ax.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/03_risk_adjusted.png", dpi=150)
    plt.close()

    # 4. Median trade size
    sz = m.groupby("classification", observed=True)["Size USD"].median().reindex(SENTIMENT_ORDER)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(SENTIMENT_ORDER, sz, color=COLORS)
    ax.set_title("Median Trade Size (USD) by Market Sentiment")
    ax.set_ylabel("Median Trade Size (USD)")
    ax.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/04_trade_size.png", dpi=150)
    plt.close()

    # 5. Totals: PnL and trade volume
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    tot = m.groupby("classification", observed=True)["Closed PnL"].sum().reindex(SENTIMENT_ORDER)
    axes[0].bar(SENTIMENT_ORDER, tot, color=COLORS)
    axes[0].set_title("Total Realized PnL by Sentiment Regime")
    axes[0].set_ylabel("Total Closed PnL (USD)")
    axes[0].tick_params(axis="x", rotation=20)

    cnt = m["classification"].value_counts().reindex(SENTIMENT_ORDER)
    axes[1].bar(SENTIMENT_ORDER, cnt, color=COLORS)
    axes[1].set_title("Trade Volume (Count) by Sentiment Regime")
    axes[1].set_ylabel("Number of Trades")
    axes[1].tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/05_totals.png", dpi=150)
    plt.close()

    print(f"\nCharts saved to ./{OUT_DIR}/")


if __name__ == "__main__":
    merged = load_and_merge()
    merged.to_csv("merged_dataset.csv", index=False)
    summarize(merged)
    make_charts(merged)

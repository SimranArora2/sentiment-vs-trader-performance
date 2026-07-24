# Trader Performance vs. Bitcoin Market Sentiment

**Assignment:** Primetrade.ai Data Science Internship — Round 0
**Author:** Simran Arora

## 1. Overview

This analysis joins the **Bitcoin Fear & Greed Index** (2,644 daily sentiment
readings, Feb 2018 – May 2025) with **Hyperliquid historical trader data**
(211,224 individual fills from 32 accounts across 246 coins, May 2023 – May
2025) on calendar date, then examines how trader behavior and performance
shift across five sentiment regimes: Extreme Fear, Fear, Neutral, Greed, and
Extreme Greed.

Only 6 of 211,224 trade rows fell outside the sentiment index's date range
and were excluded. Everything else merged cleanly.

## 2. Key Findings

### 2.1 Traders are most profitable in Extreme Greed and Fear — not Neutral markets

| Sentiment | Trades | Total PnL | Avg PnL/Trade | Win Rate* |
|---|---|---|---|---|
| Extreme Fear | 21,400 | $739,110 | $34.54 | 76.2% |
| Fear | 61,837 | $3,357,155 | $54.29 | 87.3% |
| Neutral | 37,686 | $1,292,921 | $34.31 | 82.4% |
| Greed | 50,303 | $2,150,129 | $42.74 | 76.9% |
| Extreme Greed | 39,992 | $2,715,171 | $67.89 | 89.2% |

*Win rate computed on trades with non-zero realized PnL.

The pattern is a **U-shape**: performance peaks at the emotional extremes
(Extreme Fear/Extreme Greed and plain Fear) and dips in Neutral and Greed
conditions. This suggests these traders — or their strategies — are better
tuned to capitalize on decisive, emotionally-charged markets than on
directionless, "wait and see" conditions.

![PnL and win rate by sentiment](charts/01_pnl_winrate.png)

### 2.2 Traders go long during fear and short during greed — a contrarian pattern

| Sentiment | % Open Long | % Open Short |
|---|---|---|
| Extreme Fear | 68.8% | 31.2% |
| Fear | 62.1% | 37.9% |
| Neutral | 61.7% | 38.3% |
| Greed | 42.3% | 57.7% |
| Extreme Greed | 45.1% | 54.9% |

This is a classic **contrarian / "buy the dip, sell the rip"** positioning
pattern: long bias is strongest exactly when the crowd is fearful, and short
bias takes over once the crowd turns greedy. Combined with the profitability
data above, this contrarian tilt appears to be working in this dataset,
rather than fighting the trend.

![Long/short positioning by sentiment](charts/02_long_short_bias.png)

### 2.3 Extreme Greed offers the best risk-adjusted return

| Sentiment | Mean PnL | Std Dev | Mean/Std |
|---|---|---|---|
| Extreme Fear | 71.0 | 1,628.4 | 0.04 |
| Fear | 112.6 | 1,344.8 | 0.08 |
| Neutral | 71.2 | 743.2 | 0.10 |
| Greed | 85.4 | 1,576.4 | 0.05 |
| Extreme Greed | 130.2 | 1,058.1 | **0.12** |

Extreme Greed has the highest average PnL *and* comparatively lower
volatility than the other high-return regime (Fear), giving it the best
reward-to-risk ratio of all five regimes. Extreme Fear and Greed, by
contrast, combine high volatility with lower average payoff — the least
efficient regimes to trade in this dataset.

![Risk-adjusted return by sentiment](charts/03_risk_adjusted.png)

### 2.4 Position sizing shrinks as greed intensifies

Median trade size is largest during Fear (\$736) and smallest during Extreme
Greed (\$500). Traders appear to size up when sentiment is negative
(consistent with "fear = opportunity" conviction) and de-risk into euphoric
markets — a healthy risk-management behavior, since Extreme Greed periods
often precede sharp reversals.

![Median trade size by sentiment](charts/04_trade_size.png)

### 2.5 Fear regimes drove the most cumulative profit and trading activity

Fear alone accounts for **~38%** of all trades and **~34%** of total realized
PnL in the dataset — more than any other single regime — largely because
Fear is the most frequently-occurring classification in the underlying
index (781 of 2,644 days, ~30%). Extreme Greed, while less common, was the
most *efficient* regime per trade (see 2.1 and 2.3).

![Totals by sentiment](charts/05_totals.png)

### 2.6 Fee drag is lowest in Extreme Greed

Fees consumed roughly 2.8–3.2% of gross realized PnL in Fear, Neutral, and
Greed regimes, but only **~1.0%** during Extreme Greed — another factor
behind Extreme Greed's superior risk-adjusted return.

### 2.7 Trader behavior is highly account-specific

Not all traders respond to sentiment the same way. Some accounts show
PnL swings exceeding $400K between their best and worst sentiment regime,
while others are comparatively flat across regimes — indicating a mix of
sentiment-driven discretionary traders and more systematic, regime-agnostic
strategies within the same dataset.

## 3. Suggested Trading Strategy Implications

1. **Lean contrarian, but size down as euphoria builds.** The data supports
   adding long exposure into fear and trimming/shorting into greed — but
   Extreme Greed's superior risk-adjusted numbers suggest holding (not
   fully reversing) conviction longer into strength, with smaller size.
2. **Treat Neutral as the weakest regime.** Both raw and risk-adjusted
   performance are worst in Neutral sentiment — a candidate filter for
   reducing activity or tightening risk controls when the index sits in
   the neutral zone.
3. **Segment strategies by account/trader type.** Given the wide dispersion
   in sentiment-sensitivity across accounts, a single blanket sentiment
   overlay won't fit all trading styles — cohort-level or per-strategy
   sentiment filters would likely outperform a one-size-fits-all rule.

## 4. Methodology Notes & Limitations

- Sentiment is joined at **daily granularity**; intraday sentiment shifts
  aren't captured, so trades near a day's midnight boundary or within a
  fast-moving news cycle may be mis-classified relative to the sentiment
  reading precisely in effect at execution.
- "Win rate" and PnL statistics are computed on realized (closed) PnL rows;
  many rows carry $0 PnL because they represent position-opening fills
  rather than closes.
- The dataset spans 32 accounts only — conclusions describe this specific
  trader cohort trading primarily HYPE, BTC, ETH, and SOL, and may not
  generalize to the broader market.
- Correlation, not causation: sentiment regime and trader behavior are
  observed together; the analysis doesn't establish that sentiment *causes*
  the performance differences (broader market conditions co-move with
  sentiment and likely also drive results).

## 5. Files in This Submission

```
├── README.md              # this report
├── analysis.py             # reproducible analysis + chart generation script
├── merged_dataset.csv      # joined, analysis-ready dataset
├── data/
│   ├── fear_greed_index.csv
│   └── historical_data.csv
└── charts/
    ├── 01_pnl_winrate.png
    ├── 02_long_short_bias.png
    ├── 03_risk_adjusted.png
    ├── 04_trade_size.png
    └── 05_totals.png
```

Run `python analysis.py` (with `pandas` and `matplotlib` installed) to
reproduce all tables and charts from the raw data files.

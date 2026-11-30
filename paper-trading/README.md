# Paper trading desk

Three agents trade simulated paper accounts with $5,000 split between them. Nothing here reaches a real broker.

| Agent | Account | Starts with | Setup |
|---|---|---|---|
| Pullback agent | Paper account A | $2,000 | Setup A in `PLAN.md`: a dip to the 20-day average in an uptrend |
| Breakout agent | Paper account B | $1,500 | Setup B: a close above a tight 3-week range on heavy volume |
| Sector ETF agent | Paper account C | $1,500 | Top 3 sector ETFs; holds SPY as the benchmark while rotation trails SPY |

## Pre-trade checks

Every order goes through two layers before it is placed (`engine/preflight.py`):

1. **Setup gate.** The setup must have made money in a 5-year backtest (`engine/backtest.py`) over the **last 2 years, in the same kind of market as today**, across at least 50 trades.
2. **Order review.** Each order is priced in dollars for every outcome (target, stop, a worst-5% gap, the worst trade on record, the expected result) and must pass: size, stop at least 1 ATR away, no earnings within 2 weeks, not held by another agent, at most 2 per sector, 60-day correlation under 0.85 with holdings, total risk under 6% of combined equity, bad-gap loss under 3%.
3. **Analyst review.** The daily run then reads the news on each approved order and can veto it (`python3 engine/run.py --cancel <agent> <SYMBOL> <reason>`).

## Daily run (after the US close)

```bash
python3 -I paper-trading/engine/run.py
```

Fills yesterday's orders at today's open (+$0.03/share slippage), checks stops, targets and time stops, finds new setups, runs the checks and writes `state/ledger.json`, `state/dashboard.json` and `journal.csv`. `--reset` starts every account over.

Data: Yahoo Finance daily bars and Nasdaq earnings dates. Backtests use today's large companies, which flatters past results.

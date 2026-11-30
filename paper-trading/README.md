# Paper trading desk

Five agents trade simulated paper accounts with a $50 desk split between them, plus a separate $50 moonshot test. Nothing here reaches a real broker or exchange.

Dashboard: https://claude.ai/artifact/CGNPQ5RqPxKXknBmbPZtXE (page source in `dashboard/index.html`; data file `state/dashboard.json`).

| Agent | Account | Starts with | Setup |
|---|---|---|---|
| Pullback agent | Paper account A | $15 | Setup A in `PLAN.md`: a dip to the 20-day average in an uptrend |
| Breakout agent | Paper account B | $10 | Setup B: a close above a tight 3-week range on heavy volume |
| Sector ETF agent | Paper account C | $10 | Top 3 sector ETFs; holds SPY as the benchmark while rotation trails SPY |
| Forex agent | Paper account D | $7.50 | Trend following on 7 major pairs, long or short (`engine/fxcrypto.py`) |
| Crypto agent | Paper account E | $7.50 | Trend following on 9 large coins, long only |
| Moonshot test | separate | $50 | All in at 10x on the strongest coin each day, no checks (`engine/moonshot.py`); kept out of the desk totals |

Shares and coins are fractional. A news watcher (`engine/news.py`) scans headlines for every holding, order, watchlist stock, pair and coin; a red-flag headline in the last 3 days blocks new orders there and raises an alert on holdings (`run.py --close <agent> <SYMBOL> <reason>` closes one).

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

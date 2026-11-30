# Paper Trading Plan: Swing Trading, $5,000

**Goal:** prove over at least 3 months and 40 trades that I can follow a written set of rules and make money on paper before I risk real money.

Paper trading is practice. These rules are a starting point to test, not advice to buy or sell anything.

---

## 1. Setup

| Item | Choice |
|---|---|
| Platform | **TradingView Paper Trading** (free). Set the starting balance to **$5,000** so trade sizes stay realistic. |
| Backup option | Webull paper trading, if you also want to practice in a brokerage app. |
| Account type | Treat it as a **cash account**: no margin, no shorting, no options. |
| Journal | `paper-trading/journal.csv` in this repo. Log every trade the same day. |
| Start date | ________ |
| Review date | ________ (start + 3 months) |

Why swing trading at $5,000: in the US, a margin account under $25,000 is limited to 3 day trades in any 5 trading days. Holding for days to weeks avoids that limit entirely.

---

## 2. Risk rules (the most important part)

| Rule | Value |
|---|---|
| Risk per trade | **2% of the account = $100** (the most you can lose if the stop is hit). Raised from 1% at Landon's request for paper trading. |
| Stop loss | Set **before** entry, on every trade, no exceptions |
| Position size | `shares = $100 / (entry price − stop price)` |
| Largest single position | 35% of the account ($1,750) |
| Open positions at once | 4 at most |
| Reward target | At least **2× the risk** (2R = $200 on a $100 risk) |
| Weekly loss limit | −6% ($300). Hit it, and no new trades until next week. |
| Drawdown limit | −15% from the account's high ($750). Hit it, and stop to review the rules before trading again. |
| Earnings | Don't hold through an earnings report. Check the date before every entry. |

**Example:** you want to buy at $50.00 with a stop at $47.00, so the risk is $3.00 per share. $100 ÷ $3.00 = **33 shares** ($1,650 position, under the $1,750 cap). The target is at least $56.00 (2R).

---

## 3. What to trade

- US stocks and ETFs priced over $10, with average volume over 1 million shares a day.
- Keep a **watchlist of 15 to 25 names**, rebuilt every weekend.
- Trade with the market: take new longs only while SPY is above its 50-day moving average. Below it, trade smaller or sit in cash.

---

## 4. Setups (pick one to start, add the second after 20 trades)

**A. Pullback in an uptrend** (start here)
- The stock is above a rising 50-day moving average.
- It pulls back to or near the 20-day moving average on lighter volume.
- **Entry:** the first day it closes back above the prior day's high.
- **Stop:** just below the pullback's low.
- **Exit:** at 2R, or after 10 trading days if it hasn't worked.

**B. Breakout from a base**
- The stock has moved sideways for 3+ weeks in a tight range.
- It closes above the top of the range on volume at least 1.5× average.
- **Entry:** at that close, or the next morning.
- **Stop:** back inside the range, below the breakout day's low.
- **Exit:** at 2R. Once it reaches 1R, move the stop up to the entry price.

---

## 5. Routine

**Weekend (about 60 minutes)**
1. Read the backdrop. Ask Claude for a `macro-outlook` and a `sector-review` of the strongest sectors.
2. Rebuild the watchlist from the leading sectors.
3. Run `technical-analysis` on the best 5 to 8 names and mark entry, stop and target levels.
4. Check upcoming earnings dates (`earnings-preview`) and cross off anything reporting in the next 2 weeks.

**Each trading day (about 15 minutes, after the close)**
1. Check open positions against their stops and targets.
2. Look for a setup triggering on the watchlist.
3. Place or adjust orders for tomorrow. Write the plan in the journal *before* placing the order.

**Friday**
- Fill in the week's results, and note any rule broken and why.

---

## 6. Journal: track every trade

Columns in `journal.csv`: date in, ticker, setup, entry, stop, target, shares, risk $, date out, exit, P/L $, R multiple, followed rules (Y/N), notes.

**R multiple** = P/L ÷ risk. A $200 win on a $100 risk is +2R; a full stop-out is −1R.

---

## 7. Monthly review

| Measure | What good looks like |
|---|---|
| Rules followed | 90%+ of trades |
| Win rate | 40% or better works when wins are 2R |
| Average R per trade (expectancy) | Above +0.2R |
| Largest drawdown | Under 15% |
| Biggest mistake | Named, with one fix for next month |

Ask Claude for a `portfolio-review` of open positions, and a `thesis-review` on any trade you feel strongly about.

---

## 8. When to go live

Move to real money only when **all** of these hold:
- [ ] At least 3 months and 40 trades logged
- [ ] Rules followed on 90%+ of trades
- [ ] Positive expectancy over the last 30 trades
- [ ] Never hit the 15% drawdown limit, or hit it, reviewed, and recovered

Even then, start real trading at **1% risk** ($50 a trade) for the first month. Paper fills are kinder than real ones, and real money feels different.

---

## 9. Paper-trading traps to avoid

- **Trading too big because it's fake.** Sizes must match the rules above.
- **Resetting the account after a bad run.** Keep the losses; they are the lesson.
- **Perfect fills.** Paper fills at the price you want; real orders slip. Assume $0.02–$0.05 a share worse.
- **Changing the rules mid-month.** Write the change down and start it at the next monthly review.

# Stock Desk

A six-analyst AI research team that watches the market, politics, and your Robinhood positions, then hands you trade plans you can act on and teaches you as it goes.

```
                    /stock-desk  (Head of Research)
                              │
   ┌───────────────┬──────────┼────────────┬──────────────┐
Macro & Politics  Catalyst   Technical   Fundamentals    Coach
 Fed · tariffs    Hunter     Analyst     value or trap?  lessons · quizzes
 bills · contracts earnings  scanner                     journal reviews
 Congress trades  FDA ·      entries ·
                  insiders   stops
   └───────────────┴──────────┼────────────┘
                              ▼
                        Risk Manager  (veto: bear case, sizing, your rules)
                              ▼
                 Brief → you place the order in Robinhood
```

## Setup (5 minutes)
1. **`rules.md`**: fill in your account value. Change any limits you disagree with.
2. **`portfolio.md`**: copy your Robinhood positions in (or paste a screenshot and ask Claude to fill it).
3. **`watchlist.md`**: keep the starter list or replace it with yours.

## What to say
| You say | What happens |
|---|---|
| `/stock-desk` or "morning brief" | Full team brief: market, top ideas, calendar, your positions |
| "find me stocks about to jump" | `hunt` mode: scans the whole market, not only your watchlist |
| "deep dive SOFI" | All analysts on one stock, then buy / wait / avoid |
| "check my portfolio" | Hold / trim / exit on each position |
| "what are politicians buying?" | Macro & politics analyst |
| "teach me" / "what is RSI?" | Stock coach |
| "review my trades" | Coach reads `journal/trades.md` and finds your patterns |

## The scanner
```
python3 stock-desk/scanner/scan.py           # your watchlist
python3 stock-desk/scanner/scan.py HOOD OKLO  # any tickers
python3 stock-desk/scanner/scan.py --demo     # test without internet
```
Flags unusual volume, breakouts, squeezes, oversold bounces, and stocks near 52-week lows. It uses free Yahoo Finance data, so it needs internet access to finance.yahoo.com (works on your own computer; a locked-down cloud session may block it, and the analysts fall back to web search).

## Running it on a schedule
Ask Claude: *"Run the stock desk brief every weekday at 8:40am Eastern."* That creates a scheduled task that writes a fresh brief to `reports/` before the market opens.

## How Robinhood fits in
Robinhood has no official API for placing stock trades, so the desk doesn't trade for you. Each idea comes with an exact order to enter:
**Limit buy N shares @ $X → Stop-loss sell @ $Y (Good-til-canceled).**
You stay in control of every dollar.

## What the desk can and can't do
- **Can:** find scheduled catalysts before they hit, spot unusual volume and insider buying early, map policy news to the tickers it moves, size positions so one loss doesn't hurt much, and make you a better trader.
- **Can't:** know the future. Congress trades are disclosed up to 45 days late, news can hit overnight, and a "sure thing" can drop 50%. The edge is in many good-odds bets with small losses, not one all-in call.

This is research to help you decide, not licensed financial advice.

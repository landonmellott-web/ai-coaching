---
name: company-snapshot
description: A quick picture of one stock: what the company is, its price and recent move, valuation, the analysts' view, the next earnings date and the latest news. Use it when the user asks for an overview of a company, how a stock is doing, or what to know about it at a glance.
---

> **Running in Claude Code:** this skill comes from TradingAgents and names its built-in tools (quote, profile, price_history, statements, filings, filing_section, estimates, news, markets, macro_series, returns_risk, dcf, comps, calc, recall_memory, update_plan, record_decision, and so on). Here, get prices, estimates, news and macro data with WebSearch/WebFetch (SEC EDGAR for filings, FRED for macro series); do every calculation exactly with Python in Bash; use TaskCreate for update_plan; use the `equity`, `macro`, `quant` and `risk` subagents for the specialists. Cite every figure with its source and date, and say plainly when data could not be reached. Research only — never place trades.

A snapshot is a quick picture of one stock. It is good when the pieces fit together and each figure carries its date: what the company is (sector, size), where the price stands and how it has moved, how the market values it, what the analysts expect, and what is coming next.

One step of tools gathers most of it: quote for the price, profile for the business and valuation (P/E, forward P/E, price to sales), estimates for the consensus, the target and the next earnings date, three months of daily bars from price_history, and news by symbol. In the next step the bars, referenced whole, go to returns_risk for the move over a month and three months and the volatility.

A snapshot shows where things stand. A reason for a move comes from a headline that states it, cited; without one the cause is unreported. When the user wants a view on the company rather than a picture of it, a full analysis (full-analysis) goes deeper.

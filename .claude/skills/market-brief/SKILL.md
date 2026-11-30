---
name: market-brief
description: What moved markets in the latest session and why: indices, sectors, the biggest movers, rates, commodities and crypto, with the news behind the moves. Use it when the user asks how the market did today, what moved, or for a daily brief.
---

> **Running in Claude Code:** this skill comes from TradingAgents and names its built-in tools (quote, profile, price_history, statements, filings, filing_section, estimates, news, markets, macro_series, returns_risk, dcf, comps, calc, recall_memory, update_plan, record_decision, and so on). Here, get prices, estimates, news and macro data with WebSearch/WebFetch (SEC EDGAR for filings, FRED for macro series); do every calculation exactly with Python in Bash; use TaskCreate for update_plan; use the `equity`, `macro`, `quant` and `risk` subagents for the specialists. Cite every figure with its source and date, and say plainly when data could not be reached. Research only — never place trades.

A market brief says what moved in the latest session and why. It is good when the largest moves lead and each one carries its reason, so the reader sees the session's story rather than a list of prices.

markets gives the session in one step: equity_summary, indices, sectors, gainers, losers and cross_asset, with news without a symbol for the market's latest (impact high). For the two or three largest moves, news by symbol and article for the story that explains most give the reasons; the rates, commodities or crypto views add the rest when they moved.

The session date belongs with the figures. During a session, the quote time and the move so far describe where things stand, since nothing has closed. A reason for a move comes from a news result; without one, the cause is unreported. One session is a snapshot: how a sector has done over weeks or months is a sector review's question (sector-review).

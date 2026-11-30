---
name: earnings-preview
description: What a company's next earnings report needs to show: the date, the consensus for EPS and revenue, the recent trend of results, how the stock has moved into the report, and what to watch. Use it when the user asks about upcoming earnings, what to expect from a report, or what it needs to show.
---

> **Running in Claude Code:** this skill comes from TradingAgents and names its built-in tools (quote, profile, price_history, statements, filings, filing_section, estimates, news, markets, macro_series, returns_risk, dcf, comps, calc, recall_memory, update_plan, record_decision, and so on). Here, get prices, estimates, news and macro data with WebSearch/WebFetch (SEC EDGAR for filings, FRED for macro series); do every calculation exactly with Python in Bash; use TaskCreate for update_plan; use the `equity`, `macro`, `quant` and `risk` subagents for the specialists. Cite every figure with its source and date, and say plainly when data could not be reached. Research only — never place trades.

An earnings preview sets out what is expected of the next report and what it needs to show. It is good when expectations and the recent record sit side by side, so the reader sees where the bar is and how the company has been tracking toward it.

estimates gives the next date, the EPS and revenue consensus, the analysts' ratings and targets, each with when it was refreshed; a date not yet announced is worth saying. The last few quarters from statements (income statement, quarterly; `after` pages to a fourth) show the trend of revenue, gross margin, operating income and diluted EPS against the year before, with growth worked out exactly through calc. About three months of daily bars through returns_risk show how the stock has moved into the report and its volatility, and news carries guidance, product and demand news.

What the report needs to show is an inference from these, marked as one. The data holds no past consensus, no record of earnings surprises and no options-implied move, so those are outside what the preview can state.

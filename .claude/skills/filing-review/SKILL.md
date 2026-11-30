---
name: filing-review
description: What a company's latest 10-K or 10-Q says in its risk factors and management discussion, and what changed from the filing a year before. Use it when the user asks about a company's risks as it discloses them, what its filing says, or what changed in it.
---

> **Running in Claude Code:** this skill comes from TradingAgents and names its built-in tools (quote, profile, price_history, statements, filings, filing_section, estimates, news, markets, macro_series, returns_risk, dcf, comps, calc, recall_memory, update_plan, record_decision, and so on). Here, get prices, estimates, news and macro data with WebSearch/WebFetch (SEC EDGAR for filings, FRED for macro series); do every calculation exactly with Python in Bash; use TaskCreate for update_plan; use the `equity`, `macro`, `quant` and `risk` subagents for the specialists. Cite every figure with its source and date, and say plainly when data could not be reached. Research only — never place trades.

A filing review reads what a company discloses and what changed. It is good when each point rests on the text, quoted or closely paraphrased and cited, so the reader can find it in the filing.

filings lists the company's 10-Ks and 10-Qs; the latest one the question needs and the same form a year earlier make the comparison. filing_section reads a section part by part, and each part's continue line leads to the rest. risk_factors and mdna in both filings show risks added, removed or reworded with new weight, and changes in what management says drives results, guidance and liquidity.

Each point carries the form, accession, period and filing date of its filing. A filing supports what it says, so the review names the sections and parts it read; a part left unread is a gap in the comparison, not evidence that nothing changed there.

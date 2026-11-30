# TradingAgents skills and agents

The skills in `.claude/skills/` and the agents in `.claude/agents/` (equity, macro, quant, risk) are adapted from
[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) v1.0.1 (commit 121265d), `specs/skills` and `specs/agents`,
under the Apache License 2.0 (see `TRADINGAGENTS-LICENSE`).

Changes from the originals:
- Each skill has a "Running in Claude Code" note mapping TradingAgents' built-in data tools to WebSearch/WebFetch, SEC EDGAR, FRED and Python.
- The `metadata.group` frontmatter was removed from skills.
- Agent frontmatter was converted to Claude Code subagent format (name, description); the TradingAgents tool lists, tiers and step limits were moved into a note in each agent's body.

These are research aids only. They do not place trades.

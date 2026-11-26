---
name: gbp-agency
description: Run the Google Business Profile optimization agency — find prospects, audit profiles, draft outreach, onboard clients, produce and ship monthly GBP work, check billing, and run the weekly business review. Use when the user says "run the agency", "find GBP prospects", "audit <business>", "do this month's client work", "billing check", "weekly review", or anything about the $250/mo Google Business Profile service.
---

# GBP Agency — operating console

The agency is a team of subagents in `.claude/agents/gbp-*.md`. Read `gbp-agency/README.md` for the org chart and `gbp-agency/WORKFLOW.md` for the launch plan and operating rhythm. Route each request to the right role(s) with the Agent tool, run independent roles in parallel, and always finish with a short status + next action.

## Commands (what the user may say → what to do)

| Say | Do |
|---|---|
| `status` / "what should we do today" | Run `python3 gbp-agency/scripts/pipeline.py stats` and `stale`; hand to **gbp-director** for today's top 3. |
| `prospect <niche> in <place>` | **gbp-prospector** → runs `find_prospects.py`; then top 5 → **gbp-auditor** (in parallel, one agent per business). |
| `audit <business or #id>` | **gbp-auditor** → `gbp-agency/audits/<slug>.md`. |
| `outreach <#id…>` | **gbp-sales** drafts → **gbp-compliance** checks → show the owner. Never send without explicit approval. |
| `won <#id> <contact> <email>` | `pipeline.py add-client`; **gbp-billing-monitor** confirms Stripe subscription; **gbp-client-success** sends onboarding. |
| `monthly <client|all>` | **gbp-coordinator** builds the board → **gbp-builder** changesets → **gbp-compliance** → **gbp-deployer**. |
| `reviews <client|all>` | builder drafts replies → compliance → deployer. 48-hour SLA. |
| `reports` | **gbp-client-success** writes monthly reports for all active clients. |
| `billing` | **gbp-billing-monitor** Stripe check → `reports/billing/`. |
| `weekly review` | billing + coordinator board first (parallel), then **gbp-director** writes `reports/weekly/`. |
| `research <topic|niche>` | **gbp-researcher**. |
| `grid <client|#id> "<keyword>"` / `grids all` | **gbp-insights-analyst** → `rank_grid.py`; same keywords/spacing as baseline for clients. |
| `ai visibility <client>` | **gbp-insights-analyst** AI-search spot check. |
| `review kit <client>` | `review_kit.py <place_id> "<name>"` → `clients/<slug>/review-kit.html`. |
| `growth` | **gbp-growth**: case studies, referral credits, upsell flags (`playbooks/add-ons.md`). |
| `launch plan` / "how do we get started" | Walk the owner through `gbp-agency/WORKFLOW.md`, Phase 0 checklist first. |

## Non-negotiables
- Human approval before: sending any email/DM, charging/refunding/cancelling, publishing to a client's live profile for the first time.
- Every client-facing change passes **gbp-compliance** first.
- The client is always Primary Owner of their profile.

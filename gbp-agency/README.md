# GBP Agency — Google Business Profile care, $250/month

A small, AI-staffed agency that finds local businesses with neglected Google Business Profiles, fixes them, and keeps them maintained every month for recurring revenue.

**Start here → [`WORKFLOW.md`](WORKFLOW.md)** (launch plan + daily/weekly/monthly operating rhythm). Add-ons: [`playbooks/add-ons.md`](playbooks/add-ons.md).

**Goal:** 40 clients × $250 = **$10,000 MRR**. See [`playbooks/offer-and-pricing.md`](playbooks/offer-and-pricing.md).

## The team (Claude Code subagents in `.claude/agents/`)

| Role | Agent | Job |
|---|---|---|
| Agency Director | `gbp-director` | Runs the business: weekly review, MRR, priorities, decisions |
| Coordinator | `gbp-coordinator` | Dispatches work between roles, keeps pipeline + client logs current |
| Researcher | `gbp-researcher` | Verified evidence for *why GBP matters*, niche briefs, Google changes |
| Prospector | `gbp-prospector` | Finds businesses (local or worldwide) with neglected profiles; scores them |
| Auditor | `gbp-auditor` | Scored 100-pt audit vs. top local competitors — the foot in the door |
| Sales | `gbp-sales` | Personalized outreach, follow-ups, call scripts, objection handling |
| Client Success | `gbp-client-success` | Onboarding, Manager access, monthly reports, retention |
| Builder | `gbp-builder` | Writes the work: descriptions, posts, review replies, services, photo plans |
| Compliance & QA | `gbp-compliance` | Gate before anything ships — Google guidelines + anti-spam law |
| Deployer | `gbp-deployer` | Applies approved changes to profiles, verifies live; deploys our site |
| Billing Monitor | `gbp-billing-monitor` | Stripe subscriptions, failed payments, dunning, MRR reconcile |
| Insights Analyst | `gbp-insights-analyst` | Local rank grids, competitor watch, review velocity, AI-search visibility |
| Growth | `gbp-growth` | Case studies, referrals, partnerships, upsells — markets the agency itself |

Added beyond the original list: **Insights Analyst** (rank-grid heatmaps sell audits and prove results), **Growth** (referrals, case studies, upsells), **Auditor** (the free audit is what sells), **Sales** (someone has to turn audits into calls), **Client Success** (reports are why clients keep paying), and **Compliance** (one suspended profile can cost a client and your reputation).

## The assembly line
```
 FIND            SELL                       ONBOARD              DELIVER (monthly)              GET PAID
prospector → auditor → sales → [you close] → billing → client-success → builder → compliance → deployer → client-success report
                                                         ▲                                              │
                              coordinator keeps the board · director reviews weekly · researcher feeds everyone
```

## How to run it
Open Claude Code in this repo and say e.g.:
- `run the agency: status`
- `prospect roofers in Columbus OH`
- `audit #12`
- `outreach #12 #15 #18`
- `won #12 "Jane Doe" jane@example.com`
- `monthly all` · `reviews all` · `reports` · `billing` · `weekly review`

The `gbp-agency` skill (`.claude/skills/gbp-agency/SKILL.md`) routes these to the right agents.

### Scripts
```bash
export GOOGLE_PLACES_API_KEY=...        # Google Cloud → enable "Places API (New)"
python3 gbp-agency/scripts/find_prospects.py "dentists in Dayton OH" --min-score 40
python3 gbp-agency/scripts/pipeline.py stats
python3 gbp-agency/scripts/pipeline.py list --stage prospect --top 20
python3 gbp-agency/scripts/pipeline.py move 12 contacted --note "sent email 1"
python3 gbp-agency/scripts/pipeline.py stale --days 7
python3 gbp-agency/scripts/pipeline.py add-client 12 --contact "Jane Doe" --email jane@example.com
python3 gbp-agency/scripts/rank_grid.py <place_id> "roofer" --size 5 --spacing-mi 1   # heatmap + competitor watch
pip install qrcode   # optional: embeds the QR offline
python3 gbp-agency/scripts/review_kit.py <place_id> "Business Name"              # printable QR review card
```

## Folder map
```
gbp-agency/
  playbooks/   offer & pricing · audit rubric · monthly SOP · onboarding · outreach · compliance · billing
  research/    why-gbp-matters.md (evidence file) · industries/ · changelog.md
  data/        prospects.csv · clients.csv · activity.log
  audits/      one audit per prospect
  outreach/    drafts per prospect
  clients/     <slug>/ profile.md · log.md · changesets/ · reports/   (_template/ for new clients)
  reports/     weekly/ · billing/ · board.md
  scripts/     find_prospects.py · pipeline.py · rank_grid.py · review_kit.py
  grids/       rank-grid heatmaps per business
  marketing/   case-studies/ · referrals.csv
  site/        agency landing page
```

## Setup checklist (owner)
- [ ] Pick the agency name (site uses working name **"Pinpoint Local"** — swap in `site/index.html`)
- [ ] Create a dedicated agency Google account (clients add it as **Manager**)
- [ ] Google Cloud project + Places API (New) key → `GOOGLE_PLACES_API_KEY` (expect small per-request charges beyond Google's free usage)
- [ ] Stripe: create the $250/mo product + Payment Link (`playbooks/billing-sop.md`)
- [ ] Business mailing address for outreach footers (CAN-SPAM)
- [ ] Optional: apply for Google Business Profile API access (needed for fully automated posting/replies)
- [ ] Deploy `site/` (GitHub Pages / Netlify) and put the Payment Link + booking link in it

# Launch plan & operating workflow

How we set up the agency, land the first clients, and then run it every day, week and month.
The agents do the research, drafting, building and checking. **You** do four things: approve, send, talk to owners, and close.

---

## Part 1: Launch plan

### Phase 0: Establish (days 1–3)
| # | Task | Who | Done when |
|---|---|---|---|
| 1 | Pick the agency name, buy the domain, set up a business email | You | `hello@<domain>` works |
| 2 | Business basics: LLC/sole prop, business bank account, mailing address (needed in cold-email footers) | You | Address in hand |
| 3 | Create the dedicated **agency Google account** that clients add as Manager | You | Account exists, 2-step verification on |
| 4 | Google Cloud project → enable **Places API (New)** → API key → set a budget alert ($25/mo) | You + Claude | `find_prospects.py` returns results |
| 5 | Stripe: $250/mo product, $199 rescue, `FOUNDING199` coupon, Payment Link, customer portal | billing-monitor (you approve) | Test checkout works |
| 6 | Swap the name, address, form endpoint and Payment Link into `site/index.html`; deploy | deployer | Live URL loads on a phone |
| 7 | Researcher: niche briefs for the 2 launch niches | researcher | `research/industries/*.md` |
| 8 | Apply for Google Business Profile API access (approval takes weeks; start now) | You | Application submitted |

**Launch niches:** pick 2 from home services (roofing, HVAC, plumbing, landscaping), dental/chiro, or auto repair. These are high ticket, rely on calls, and are full of neglected profiles. Start in your own city plus 2–3 neighboring towns.

### Phase 1: First 5 clients (weeks 1–4): "founding clients"
Goal: 5 paying clients at the founding rate ($199/mo for 12 months, in exchange for a testimonial and case study).

**Weekly quota (the whole game at this stage)**
| Activity | Per week | Agent |
|---|---|---|
| Prospects found & scored | 150 | prospector |
| Audits + rank grids for the top scorers | 40 | auditor + insights-analyst |
| Personalized emails sent (you hit send) | 40 new + follow-ups | sales → compliance → you |
| Walk-ins / phone calls to local prospects | 10 | You, with a printed audit + free review kit |
| Sales calls held | 3–5 | You |

**Expected math:** 40 audited emails/week at ~5% reply = 2 conversations; plus 10 walk-ins at ~20% = 2 conversations. About 4 conversations/week → 1–2 closes/week → **5 clients by week 4**.

**Walk-ins are your unfair advantage locally.** A printed audit with a red rank grid and a free QR review card, handed to an owner in person, beats any email.

### Phase 2: Systemize (months 2–3) → 10–15 clients
- Price returns to **$250/mo** for every new client once the 5 founding spots are filled.
- Turn on the scheduled automations (Part 3).
- First case study (client at month 3) → put it on the site → use it in email 3 of the outreach sequence.
- Launch the referral program and pitch 3 partners (web designer, bookkeeper, chamber of commerce).
- Delivery target: ≤ 2.5 hrs/client/month. Track it. If it's over, find out which step is slow and fix the template.

### Phase 3: Scale (months 4–12) → 40 clients / $10k MRR
- Expand: next 2 niches, then nearby cities, then any city (everything is remote).
- Add-ons (`playbooks/add-ons.md`) push revenue per client from $250 to about $290.
- At ~20 clients, hire a part-time VA to apply changesets and make the review-request sends. The agents write the checklists for them.
- If GBP API access is approved, automate post publishing and review replies with the deployer.

### Milestones
| Milestone | Target date | MRR |
|---|---|---|
| First client | Week 2 | $199 |
| 5 founding clients | Week 4 | ~$1,000 |
| 15 clients | Month 3 | ~$3,500 |
| 25 clients | Month 6 | ~$6,000 |
| 40 clients | Month 12 | $10,000+ |

---

## Part 2: Operating workflow

### The client lifecycle
```
FIND           QUALIFY                 SELL                     ONBOARD (≤5 days)            DELIVER (monthly)                     KEEP
prospector ──▶ auditor + insights ──▶ sales ─▶ compliance ─▶ YOU send / call / close ─▶ billing ─▶ client-success ─▶ builder ─▶ compliance ─▶ deployer ─▶ insights + client-success report ─▶ growth (case study, referral, upsell)
   score 0–100    audit /100 + grid      drafts      gate         Payment Link            Stripe     Manager access     changeset     PASS/FAIL     live + verified   by the 5th
```

### Daily (30–60 min of your time)
| When | What | Command | Agents |
|---|---|---|---|
| Morning | "What should we do today?" | `status` | director |
| Morning | Approve and send today's outreach drafts | `outreach <ids>` | sales → compliance |
| Midday | Approve review replies (48h SLA) | `reviews all` | builder → compliance → deployer |
| Afternoon | Calls, walk-ins, closes. Log each one: `pipeline.py move <id> <stage> --note ...` | n/a | You |

### Weekly
| Day | What | Command |
|---|---|---|
| Mon | Weekly review: MRR, pipeline, delivery, cash, top 3 priorities | `weekly review` |
| Mon | Prospecting batch (150 prospects) + audits for the top 40 | `prospect <niche> in <city>` |
| Tue–Fri | Publish the week's post for each client | `monthly all` (deployer step) |
| Fri | Billing check + stale deals (no activity in 7 days) | `billing` · `pipeline.py stale` |

### Monthly
| Day | What | Command |
|---|---|---|
| 1st | Billing reconcile: Stripe vs. `clients.csv` | `billing` |
| 1st–3rd | Rank grids (same keywords/spacing as baseline) | `grids all` |
| By 5th | Client reports sent | `reports` |
| Week 1 | Build next month's posts/changesets → compliance → schedule | `monthly all` |
| Mid-month | Upsell & case-study scan; referral credits | `growth` |
| Last week | Researcher: "what changed at Google" note | `research changelog` |

### Quarterly
Category/attribute/description review, NAP citation check, refresh the review kit, pricing review (director), add-on review.

---

## Part 3: Scheduled automations (turn on once there's data)

These run as Claude scheduled tasks and drop results into the repo for you to review. None of them sends emails or charges cards. Those stay with you.

| Automation | Schedule | What it does |
|---|---|---|
| Monday brief | Mon 7:40 am | `status` + `weekly review` → `reports/weekly/` |
| Review watch | Mon & Thu | New reviews on client profiles → draft replies for approval |
| Billing check | Daily | Failed payments, past-due, cancellations → `reports/billing/` |
| Stale-deal nudge | Fri | Deals with no activity in 7 days → follow-up drafts |
| Monthly grids + reports | 1st of month | Rank grids → report drafts for every active client |
| Google changelog | Last Fri of month | Researcher checks for GBP feature/policy changes |

Prerequisites: Places API key and Stripe set up, at least one client, and the repo pushed so scheduled sessions can read it.

---

## Part 4: Who does what

| You (human) | The agents |
|---|---|
| Approve and **send** every outreach email | Find, score, audit, grid, draft |
| Sales calls, walk-ins, closing | Prep call notes, objection handling |
| Approve any money action (refunds, price changes) | Monitor Stripe, draft dunning |
| Approve the first live change on each client profile | Build changesets, compliance-check, write apply checklists |
| Relationships, case-study permission, referrals | Reports, case-study drafts, upsell flags |

## KPIs the director watches
Prospects/week · audits/week · reply rate (target ≥ 5%) · close rate of calls (target ≥ 30%) · clients · MRR · churn (< 4%/mo) · delivery hours/client (≤ 2.5) · on-time reports (100%) · review-reply SLA (100% < 48h).

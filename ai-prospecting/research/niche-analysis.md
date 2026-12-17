# AI-Implementation Niche Analysis — Mellott Marketing / Landon Mellott (York, PA)

*Researched 2026-12-17. Sources are linked inline. Anything marked **[EST]** is my own estimate or arithmetic, not a published figure. Many adoption surveys come from vendors (Intuit, AppFolio, ServiceTitan, Clio, and others), so their definitions of "using AI" differ. Treat them as direction, not precision.*

---

## TL;DR

**#1 niche: small and mid-size distributors and manufacturers (10–250 employees), especially in the York / Lancaster / Harrisburg corridor.**
**Offer: "Inbox-to-Order." AI reads emailed purchase orders and RFQs (PDF, Excel, email body), turns them into clean ERP-ready orders and quote drafts, and a person approves them in a review queue.**

Why this one:
1. **Documented #1 use case.** Among distributors that are implementing AI, 62% use it for order automation, and email order automation "leads the pack" ([Distribution Strategy Group, State of AI in Distribution 2026](https://distributionstrategy.com/2026/02/distributors-reach-an-ai-inflection-point/)). 63% are still only piloting or exploring, so most of the market hasn't bought yet.
2. **A pricing gap.** The enterprise tool (Conexiom) is roughly $10k/yr and up, sold to SAP-class companies ([SAP listing](https://www.sap.com/products/crm/partners/ecmarket-inc-conexiom-ai-for-sap-commerce-cloud.html)). A 25-person distributor on QuickBooks, Acumatica, Epicor Prophet 21 or Sage has no affordable done-for-you option.
3. **Hard ROI.** Manual order entry takes about 8–12 minutes per order ([TradeCentric](https://tradecentric.com/?p=11647)), error rates run about 1–3% (APQC, via [OrderEase](https://www.orderease.com/blog/order-errors-exposed-the-hidden-costs-of-manual-order-entry)), and a wrong-SKU error costs about $80–220 ([vendor estimate](https://mirage-blog.pages.dev/blog/order-entry-errors-cost-distributors/)). Owners can price an order-entry clerk.
4. **Local density.** York-Hanover MSA has about 32,300 manufacturing jobs as of Dec 2025 ([FRED YORK642MFG](https://fred.stlouisfed.org/series/YORK642MFG)), and production jobs are 11% of local employment versus 6% nationally ([BLS](https://www.bls.gov/regions/mid-atlantic/news-release/2022/occupationalemploymentandwages_york_20220831.htm)). The region is also a distribution and logistics corridor along I-83 and I-81.
5. **Not an AI receptionist, and not crowded.** No Upwork freelancer or local agency is packaging this for $1–2k/month in Central PA. AI receptionists are a crowded, price-compressed category, with tools from about $29/mo and dozens of vendors ([Vellum roundup](https://www.vellum.ai/blog/best-ai-receptionist-for-small-business), [StartupHub 20-vendor list](https://www.startuphub.ai/insights/best-ai-receptionists-service-businesses-2026.md)).
6. **Claude can build most of it.** It is LLM document extraction plus a mapping table plus a CSV/API export plus a small review UI. That is squarely within what a coding agent can build and maintain.

**#2 backup niche: independent P&C insurance agencies.** About 37,000 agencies, AI use up from 15% to 46% in two years, and two-thirds plan to increase AI use. The offer would be a COI-request and renewal-inbox autopilot. Section 4 covers why it ranks second.

---

## 1. Scorecard

Scores run 1–5, where 5 is best for Landon. "Solo delivery" means how much of the work Claude can build and run.

| Niche | US businesses | AI intent | Willingness to pay | Competition (5 = open) | Solo delivery | Local density (York) | Recurring / product potential | **Total** |
|---|---|---|---|---|---|---|---|---|
| **Distributors / manufacturers (PO & RFQ processing)** | ~430k wholesale establishments (older Census count) | 4 | 5 | 4 | 4 | 5 | 5 | **31** |
| Independent insurance agencies (COI, renewals) | ~37,000 | 4 | 4 | 3 | 3 | 3 | 5 | **25** |
| Property management (maintenance triage, tenant comms) | ~335,000 (most tiny) | 4 | 3 | 2 | 3 | 3 | 4 | **22** |
| CPA / tax firms (intake, doc chase) | ~85k accounting + ~125k tax prep | 5 | 3 | 2 | 3 | 3 | 3 | **22** |
| PI / family law (intake, drafting) | ~50k PI; ~418k total law firms | 4 | 5 | 2 | 2 | 2 | 3 | **21** (high ticket, high liability) |
| HVAC / plumbing / electrical | ~118k HVAC alone | 3 | 3 | 2 | 4 | 4 | 3 | **22** (overlaps Pinpoint Local) |
| Dental / med spa | ~178k dental | 3 | 4 | 1 | 2 | 3 | 3 | **19** (HIPAA, receptionist-saturated) |
| Real estate brokerages | many, agent-level budgets | 4 | 2 | 1 | 4 | 3 | 2 | **19** |

---

## 2. Niche-by-niche detail

### 2.1 Distributors and manufacturers: order entry, RFQ and quote processing ★ #1

- **Population:** 435,521 wholesale establishments with payroll in the 2002 Economic Census, about 429,500 in 2008 ([Census archive](https://webarchive.library.unt.edu/eot2008/20090507212057mp_/http:/www.census.gov/econ/census02/data/industry/E42.HTM)). The current 2022 Economic Census tables are [here](https://www.census.gov/data/tables/2022/econ/economic-census/naics-sector-42.html), but I didn't extract a figure from them. Manufacturing adds about 240k more establishments **[EST, not verified this session]**. Locally, York-Hanover has about 32.3k manufacturing jobs ([FRED](https://fred.stlouisfed.org/series/YORK642MFG)).
- **Typical revenue:** Small distributors run about $5M–$50M/yr. Margins are thin (low single digits net), so labor savings matter **[EST, industry common knowledge]**.
- **AI intent:** 63% are piloting or exploring AI, 27% implement at scale, and 62% of implementers use AI for order automation ([DSG 2026](https://distributionstrategy.com/2026/02/distributors-reach-an-ai-inflection-point/), [PDF](https://distributionstrategy.com/wp-content/uploads/2026/02/State_Of_AI_in_Distribution2026-3.pdf)). Industrial Distribution's June 2025 survey found only 29% using AI ([inddist](https://www.inddist.com/home/article/22950770/practical-ai-for-industrial-distribution)), which means most of the market is still untouched. In a Dec 2026 plumbing/HVAC distributor roundtable, "order entry emerged as the most established application of AI," and participants named outdated ERPs as the blocker ([DSG Dec 2026](https://distributionstrategy.com/2026/12/plumbing-and-hvac-distributors-put-ai-to-work-as-outdated-erp-systems-slow-progress/)). MDM/NAW also published a 400-distributor AI investment paper ([PDF](https://www.descartes.com/sites/default/files/media/documents/2026-05/MDM-NAW-Research-Paper-In-Pursuit-of-Value-Where-400-Distributors-are-Investing-in-AI-Today-April-2026.pdf)).
- **Repetitive workflow AI fixes:**
  - Customer POs arrive as PDF or Excel attachments or in the email body. A CSR re-keys each line into the ERP, cross-references customer part numbers to internal SKUs, checks price and availability, and sends an acknowledgment.
  - RFQs arrive the same way. Someone builds a quote line by line.
  - Secondary workflows: vendor invoices (AP), ship-date and tracking replies ("where's my order?"), and spec-sheet lookups.
- **Cost of the pain:** 8–12 minutes per order ([TradeCentric](https://tradecentric.com/?p=11647)). Cost per manually processed order is cited at $30–80 (IFO via [OrderEase](https://www.orderease.com/blog/true-cost-b2b-order-processing)), though that range is vendor-sourced and wide. Error rates are 1–3% (APQC). Hackett puts median order cost at $8.30 versus $2.70 for the top quartile ([via search results](https://www.logisticsmgmt.com/article/benchmarks_with_becky_partida_sales_order_automation_benefits_the_supply_ch/automation)).
  - **[EST] Example:** a distributor doing 60 emailed orders a day × 10 minutes = 10 hours a day, about 1.25 FTE. At about $45–55k loaded per CSR in Central PA, that's roughly $55–70k/yr in labor before error costs.
- **Price buyers pay:** Conexiom is about $10k/yr minimum for one SAP product ([SAP](https://www.sap.com/products/crm/partners/ecmarket-inc-conexiom-ai-for-sap-commerce-cloud.html)). Esker and Conexiom are quote-only ([G2](https://www.g2.com/compare/conexiom-vs-esker)). Agency benchmarks: setup $2k–10k, retainers $1k–3.5k/mo for SMBs ([DigitalAgencyNetwork](https://digitalagencynetwork.com/ai-automation-pricing/), [dev.to 2026 pricing](https://dev.to/jahanzaibai/what-do-ai-automation-services-actually-cost-the-2026-pricing-reality-595k)).
- **Competition:** Enterprise vendors (Conexiom, Esker, Epicor's built-in AI order automation per [Epicor](https://www.epicor.com/en/blog/technology-and-data/why-ai-order-automation-is-becoming-a-competitive-advantage-for-distributors/)) sell up-market and through ERP partners. The space is thin for 10–100-person shops on QuickBooks, Acumatica, older Prophet 21 or Sage 100. **Moderate competition, and open locally.**
- **Solo delivery difficulty: medium.** Extraction is easy for a modern LLM. The hard parts are:
  - SKU cross-reference mapping (customer part number to internal SKU)
  - ERP write-back
  - Trust: no order may post without human approval at first
  - **Mitigation:** Phase 1 never writes to the ERP. It produces a validated, ERP-import-ready CSV or review screen that a CSR approves. Most ERPs (QuickBooks, Acumatica, P21, Sage 100, NetSuite) support CSV or API sales-order import.

### 2.2 Independent insurance agencies: COI requests, renewals, policy-change email ★ #2

- **Population:** About 37,000 independent agencies in 2026, down from 39,000 in 2024. Average staff grew from 8.2 to 9.9 ([Insurance Journal](https://www.insurancejournal.com/news/national/2026/09/24/886639.htm), [Big I Agency Universe](https://www.independentagent.com/agency-universe-study/)).
- **Revenue:** Typically about $1M–$5M commission revenue for a 10-person agency **[EST]**. Three in four agencies saw revenue rise ([IB Mag](https://www.insurancebusinessmag.com/us/news/technology/independent-agency-revenue-rose-at-three-in-four-firms-as-ai-adoption-tripled-big-i-study-finds-590958.aspx)).
- **AI intent:** Agency AI use went from 15% to 46% in two years. Big I ACT's 2026 Tech Trends: 33% experimenting, 22% limited use, 8% embedded in daily workflows, 31% not using; two-thirds plan to increase use ([Insurance Journal](https://www.insurancejournal.com/magazines/mag-features/2026/03/09/860642.htm), [ACT PDF](https://www.independentagent.com/wp-content/uploads/2026/02/26_ACT_TechTrendsReport.pdf)). 65% of agency employees used AI at work in the past year, up from 37% ([Liberty Mutual via IB](https://www.insurancebusinessmag.com/us/news/technology/agents-are-using-ai--their-agencies-mostly-arent--why-593372.aspx)). The headline that "agents use AI, agencies mostly don't" is exactly the implementation gap.
- **Workflows:**
  - Certificate-of-insurance requests from contractors' GCs and lenders
  - Renewal remarketing prep
  - Endorsement and policy-change emails
  - Loss runs
  - ACORD form filling
  - Quote comparison summaries
- **Price buyers pay:** Mach5Agent costs $247–597/mo; NowCerts AMS costs $99–149/mo and includes client-issued COIs ([GetApp](https://www.getapp.com/insurance-software/a/nowcerts)). Sonant flat subscriptions run $200–2,000/mo ([Sonant](https://www.sonant.ai/blog/ai-in-insurance-cost)). Nine of 16 AI insurance tools don't publish prices.
- **Competition:** Medium and rising. The AMS vendors (Applied Epic, Vertafore, HawkSoft, EZLynx) are adding AI, and a lot of the vendor activity is AI receptionists.
- **Solo difficulty: medium-high.** AMS APIs are gated or partner-only. You end up working through email, a portal and a browser, and carrier-specific E&O sensitivity means every output needs human review.
- **Why it's #2 and not #1:** lower ticket size, harder integrations, and many agencies already get some COI self-service through their AMS. It's still a strong second vertical. Many local contractors need COIs, and Landon already knows contractors and builders.

### 2.3 Property management: maintenance triage, tenant comms, lease abstraction

- **Population:** About 335,293 property-management businesses (245k residential, 80k nonresidential) in 2025 ([IBISWorld](https://www.ibisworld.com/united-states/number-of-businesses/property-management/1356/)). Most are very small.
- **AI intent:** Usage rose from 21% (2023) to 45% (mid-2025) to 58% (2026), and "no plans" fell from 51% to 20% ([IREM/AppFolio](https://www.irem.org/about-irem/media/irem-and-appfolio-release-new-research-on-how-ai-is-transforming-property-management), [AppFolio 2026](https://www.appfolio.com/blog/ai-adoption-real-estate-2026)). Buildium's figure is 58% in 2025 ([Buildium](https://buildium.com/blog/tech-shifts-property-managers-cant-ignore)).
- **Price benchmarks:** Property Meld costs $1.60–2.00 per unit per month ([Property Meld](https://propertymeld.com/pricing/)). EliseAI is estimated at $3–6 per unit with a ~$25k annual minimum (third-party estimate). Latchel's managed triage is about $25 per unit ([SFAI Labs](https://sfailabs.com/guides/how-much-does-maintenance-triage-automation-cost)).
- **Competition: high.** AppFolio (Realm-X), Buildium, EliseAI, Lula, Vendoroo and others bundle AI into the platform the manager already pays for. A third-party agency fights against "it's included in AppFolio."
- **Solo difficulty: medium.** Pricing is per unit, so a 300-door manager is about a $500–900/mo ceiling.
- **Verdict:** a decent add-on, but not the lead niche.

### 2.4 CPA and tax firms

- **Population:** About 85k accounting businesses and about 125k tax-prep businesses (IBISWorld 2025, [accounting](https://www.ibisworld.com/united-states/number-of-businesses/accounting-services/1398/), [tax prep](https://www.ibisworld.com/united-states/number-of-businesses/tax-preparation-services/1399/)). Census counts 137,069 employer establishments in NAICS 5412 for 2023 ([via Tailride](https://tailride.so/blog/accounting-industry-statistics-2026)).
- **AI intent:** the highest of any niche here:
  - 88% use AI for at least one client service (Intuit 2026)
  - 78% plan to increase AI investment ([Wolters Kluwer](https://www.wolterskluwer.com/en/expert-insights/future-ready-accountant-report-2025-key-findings))
  - Weekly AI tax research rose from 33% to 60% ([Blue J/CPA.com](https://www.cpapracticeadvisor.com/?p=185545))
  - 63% of AI-using firms have no AI policy (Rightworks)
  - Small firms lag: only 35% of 1–3-person firms are "proactive/optimized" versus 63% of large firms ([Thomson Reuters](https://tax.thomsonreuters.com/blog/tax-industry-trends-2026-why-accuracy-is-the-new-standard-for-ai/))
- **Price benchmarks:** TaxDome's AI add-on is $200/mo for the whole firm. SmartVault SmartRequestAI is $12.50 per return ([TaxDome](https://taxdome.com/pricing), [CPA Practice Advisor](https://www.cpapracticeadvisor.com/2025/07/22/smartvault-to-launch-smartrequestai-to-automate-document-collection-and-client-intake-process-for-tax-professionals/165337/)).
- **Problems for Landon:**
  1. The practice-management platforms already sell the obvious AI features cheaply.
  2. **Timing:** tax season runs roughly January 15 to April 15. Firms won't take a new implementation project for the next four months.
  3. Data-security and IRS Pub 4557 / WISP compliance expectations are high.
- **Verdict:** pitch an "AI policy + secure workflow setup" in May–June, not now.

### 2.5 Personal-injury and family law

- **Population:** about 50,435 PI firms and 417,722 total law firms (IBISWorld 2025, [PI](https://ibisworld.com/united-states/number-of-businesses/personal-injury-lawyers-attorneys/4812), [law firms](https://www.ibisworld.com/united-states/number-of-businesses/law-firms/1389)).
- **AI intent:** about 79% of legal professionals use AI. Solo and small-firm use is high (~67–72%), but only 4–8% use it in a more advanced way ([Clio 2025](https://www.clio.com/blog/solo-small-law-firms-highlights-2025-legal-trends/)).
- **Workflows:** intake qualification, medical-record chronologies, demand letters, discovery summaries.
- **Value:** PI firms pay a lot. A demand-letter tool can be worth thousands per case.
- **Competition: heavy.** EvenUp, Supio, Eve, Clio Duo and others are funded vertical AI companies, and PI intake is a crowded AI-receptionist sub-niche.
- **Risk:** ABA Formal Opinion 512 duties, hallucination liability, and privileged data. A non-lawyer solo operator carries real risk building drafting tools.
- **Verdict:** high ticket, but not where to start.

### 2.6 HVAC, plumbing and electrical

- **Population:** about 118,433 HVAC contractors ([IBISWorld](https://www.ibisworld.com/united-states/number-of-businesses/heating-air-conditioning-contractors/1945/)).
- **AI intent:** HVAC 46%, electrical 43%, plumbing 39% (Housecall Pro 2025, [PDF](https://www.housecallpro.com/wp-content/uploads/2025/07/071525-AI-Industry-Report-final.pdf)). ServiceTitan's figures are 62–69% ([press](https://www.servicetitan.com/press/servicetitan-report-finds-contractors-shifting-focus-from-ai-adoption-to-implementation-and-productivity)). 73% say early adoption is an edge, but "not knowing where to start" is the biggest hurdle.
- **Competition:** ServiceTitan, Housecall Pro and Jobber all bundle AI, and AI receptionists target this vertical heavily.
- **Overlap:** Landon's Pinpoint Local (GBP plus missed-call text-back) already serves local service businesses. Treat this vertical as an upsell from that funnel, not a new niche.

### 2.7 Dental and med-spa groups

- **Population:** about 177–181k dental businesses (IBISWorld) or about 120k practices (VerticalIQ).
- **Workflows:** insurance verification, recall, treatment-plan follow-up.
- **Competition:** heavy (Weave, Dentrix and NexHealth AI, and countless AI receptionists).
- **Constraints:** HIPAA BAAs are required, and PHI handling is a liability for a solo operator.
- **Verdict:** skip as a lead niche.

### 2.8 Real estate brokerages

- **Budgets and buyers:** budgets are per agent and small, and agents buy cheap tools themselves. Floridarealtors reports that "AI use outpaces office policies and training" ([link](https://floridarealtors.org/news-media/news-articles/2026/09/ai-use-outpaces-office-policies-and-training)).
- **Fit:** low-ticket, but it fits the existing 3D-tour and builder relationships.
- **Verdict:** not a lead AI-implementation niche.

---

## 3. Pricing benchmarks (for anchoring)

| Source | Setup | Monthly |
|---|---|---|
| SMB AI-automation agencies 2026 | $2k–8k hybrid; $1.5k–12k basic build | $1k–3.5k/mo; $500/mo for a single-workflow bot ([DAN](https://digitalagencynetwork.com/ai-agency-pricing/), [dev.to](https://dev.to/scalelogix_ai/how-to-price-ai-agency-services-in-2026-a-complete-guide-for-operators-5f26), [Taskip](https://taskip.net/ai-automation-agency-pricing/)) |
| Upwork n8n/Make/AI-agent freelancers | Single workflow $500–2k; multi-app $2k–8k | Median offers $22–36/hr; Upwork's own n8n guide says $40–100/hr ([analysis](https://ascendautomationagency.github.io/upwork-analysis/upwork-analysis.html), [Upwork](https://www.upwork.com/resources/upwork-hourly-rates)) |
| Enterprise order automation (Conexiom) | — | ~$10k+/yr, 1-year minimum (one SAP listing) |

**Takeaway:** a local, accountable implementer who sells an outcome ("orders entered while you sleep") can charge $1–2.5k/month. An Upwork freelancer can't, because owners pay for ownership of the result, not hours.

---

## 4. Recommendation: Inbox-to-Order for Central PA distributors and manufacturers

### 4.1 Ideal customer profile
- Wholesale distributors (industrial MRO, plumbing/HVAC/electrical supply, building materials, packaging, food service, fasteners) and job-shop or contract manufacturers that take emailed POs and RFQs.
- 10–250 employees and $5M–$100M revenue, within about 90 minutes of York (York, Lancaster, Harrisburg, Hanover, Baltimore north). Landon can show up in person, which is a differentiator.
- **Buying signals:**
  - Job postings for "Order Entry Specialist," "Inside Sales / Customer Service Rep – order entry," "Quoting Specialist" or "Estimator" (Indeed, LinkedIn, PA CareerLink). Each posting is a $40–55k/yr problem the AI work addresses.
  - "Email your PO to orders@…" on the website
  - An ERP named in job ads (P21, Eclipse, Acumatica, Sage 100, QuickBooks Enterprise, Epicor Kinetic, NetSuite)

### 4.2 Productized offer: three tiers
*All prices are **[EST] proposals**. Per REPLY-RULES.md, Landon must approve them before any go out, and none go in first-touch emails.*

| | **Pilot: "Order Inbox Autopilot"** | **Core: "Inbox-to-ERP"** | **Pro: "AI Inside Sales Desk"** |
|---|---|---|---|
| Setup | **$1,500** (credited toward Core if they upgrade within 60 days) | **$4,500** | **$9,500** |
| Monthly | **$500/mo** | **$1,250/mo** | **$2,500/mo** |
| Scope | 1 shared inbox; AI extracts each PO into a validated order sheet (Google Sheet or web review screen); flags missing or odd fields; drafts the order acknowledgment | Everything in Pilot, plus customer-part-number-to-SKU cross-reference table, price check against price list, ERP-ready CSV or API import, exception queue, up to ~2,000 orders/mo | Everything in Core, plus RFQ-to-quote drafting from price list and stock, "where's my order" auto-replies from ERP or shipping data, vendor-invoice (AP) capture, multiple inboxes and branches, monthly ROI dashboard, quarterly new-workflow build |
| Proof | 14-day free "shadow run" on last month's POs, with an accuracy report | Hours-saved report | Monthly ROI review call |
| Typical buyer | 15–40 employees, 20–60 orders/day | 40–150 employees | Multi-branch, 150+ employees |

**ROI line for the pitch:** "If one CSR spends 4 hours a day keying POs, that's about $25k a year. Core costs about $15k a year and works nights and weekends." **[EST]**

### 4.3 Revenue model [EST]

**Conservative case:**

| Month | Active clients (mix) | MRR | Setup fees collected (cumulative) |
|---|---|---|---|
| 3 | 2 (1 Pilot, 1 Core) | $1,750 | $6,000 |
| 6 | 5 (2 Pilot, 3 Core) | $4,750 | $18,000 |
| 12 | 10 (2 Pilot, 6 Core, 2 Pro) | $13,500 | ~$50,000 |

- **Year-1 gross:** about $50k setup plus about $85k cumulative MRR, roughly **$135k**.
- **Exiting at** about **$160k ARR**.
- **Direct costs:**
  - LLM extraction runs about $0.01–0.10 per order **[EST]**, so about $20–150/mo per client.
  - Hosting is about $50–200/mo total.
  - Gross margin is about 85–90%.
- **Upside case:** 20 clients at about $1,400 average is about $28k MRR, roughly $336k ARR. That's the realistic ceiling for one person plus Claude before needing a part-time implementation helper.

### 4.4 What must be built

The build is reusable across clients, and Claude can build it:
1. **Inbox connector:** Gmail or Microsoft 365 via API, or forwarding to a dedicated address. Watches for POs and RFQs and classifies each email (PO, RFQ, status inquiry, other).
2. **Extraction engine:** Claude API with structured JSON output for header (customer, ship-to, PO number, dates, terms) and line items (customer part number, quantity, UoM, price). Handles PDF, XLSX, CSV, email body and scanned images.
3. **Validation layer:**
   - Customer lookup
   - Cross-reference table (learns from each approval)
   - Price-list check
   - Duplicate-PO check
   - Confidence scores that route anything uncertain to the exception queue
4. **Review UI:** a simple web app (Next.js + Supabase/Postgres, or a Lovable build). Side-by-side view of the PO document and extracted order, with one-click approve or edit. Every edit improves the mapping table.
5. **ERP output adapters:** start with a CSV template per ERP, then add API adapters for QuickBooks Online/Enterprise, Acumatica, NetSuite and Epicor P21.
6. **Acknowledgment and quote drafts:** AI-drafted reply emails, sent only after human approval at first.
7. **ROI dashboard:** orders processed, minutes saved, error catches.
8. **Sales assets:** a 90-second demo video (screen recording of a real-looking sample PO flowing to an approved order, with an AI voice-over), a one-page ROI calculator, and a free "shadow run" offer.

### 4.5 What can be automated vs. what Landon must do

| Claude / automation | Landon personally |
|---|---|
| Lead list building (job postings for order-entry roles; ERP mentions; local distributor directories) | Approve the final prospect list (no past or current clients) and pricing |
| Personalized cold-email drafts, demo-video script, voice-over and edit | Be on the 20–30 min discovery call; do on-site visits (big trust lever locally) |
| Building the product, per-client configuration, cross-reference table import from client spreadsheets | Get access: inbox delegation, ERP import credentials, price-list exports (needs the client's IT/owner) |
| Shadow-run accuracy reports, monthly ROI reports | Sign the agreement; set up a DPA/NDA; decide insurance (tech E&O policy recommended) |
| Monitoring, exception alerts, prompt and mapping tuning | Quarterly business review with each client; upsell to Pro |

### 4.6 Risks and honest caveats
- **ERP variety** is the main delivery risk. Mitigation: phase 1 is CSV export plus human approval, so there's no write access until accuracy is proven.
- **Data handling:** order data is commercially sensitive but not PHI or PII-heavy, which is far easier than dental or law. Still use a written data policy and the Claude API with zero retention where possible.
- **Sales cycle:** owner-led distributors decide fast (2–6 weeks) if the ROI is obvious, but they're skeptical of "AI guys." The free shadow run on their own historical POs is the closer.
- **December timing:** the holiday slowdown means first meetings likely land in the first two weeks of January, which is fine. Many distributors plan Q1 improvements then.
- **Statistics:** many of the cost and error figures come from automation vendors. Lead with the prospect's own numbers (orders per day × minutes), not industry stats.

---

## 5. "Build a software product" gap: OrderPilot (working name)

**Gap:** Order automation is a proven, budgeted need, but today's tools are enterprise-priced and quote-only (Conexiom, Esker), or bundled only inside big ERPs (Epicor). There is no self-serve, $300–1,500/mo "AI order desk" for the roughly 100k+ US distributors and manufacturers with 10–100 employees running QuickBooks, Acumatica, Sage or older P21/Eclipse. **[EST: count of SMB distributors with 10–100 employees not verified; the Census table should be pulled before investor-grade use.]**

**Product:** a multi-tenant SaaS built from the same code as the service:
- Connect an inbox
- Upload a price list and customer cross-reference
- Pick an ERP template
- Approve orders in the queue
- Usage-based tiers: Starter $349/mo (500 orders), Growth $799/mo (2,000), Pro $1,499/mo (6,000 plus RFQ quoting). Optional $1,500 white-glove onboarding.

**Income potential [EST]:**
- 50 customers × $700 average = $35k MRR (about $420k ARR)
- 200 customers = about $1.7M ARR
- Gross margin 80%+ (LLM cost is cents per order)
- **Path:** sign the first 5–10 local service clients in Q1 2027 (they fund development and supply real PO samples), productize in Q2, then sell nationally through ERP partner and VAR channels, distributor associations (NAW, ASA for plumbing/HVAC supply, NAED for electrical) and LinkedIn.

**Note on the 3D-tour analogy:** 3D tours are a product sold to home builders. OrderPilot is the same model: a done-for-you service first, then a resellable product.

**Secondary product idea (insurance):** a "COI Desk" that reads certificate requests from email, fills ACORD 25 from the agency's stored policy data, and queues it for CSR approval. Price would be about $299–599/mo per agency. It's a smaller market (37k agencies) with harder integrations, so it's the second product, not the first.

---

## 6. Next actions (to reach "2 leads")
1. Pull 40–60 York/Lancaster/Harrisburg/Hanover distributors and manufacturers with open order-entry, CSR or quoting roles or a published "email your PO" address. Check every domain against Gmail history (past and current clients are excluded).
2. Build a 90-second demo using a synthetic sample PO (no real customer data) and the review screen.
3. Cold email the decision-maker (owner, GM, operations or CSR manager). Hook: "noticed you're hiring an order-entry specialist." Offer: a free 14-day shadow run on last month's POs. No price in writing.
4. Follow up twice. For local targets, Landon drops by with a printed one-page ROI sheet.
5. Run the first two shadow runs, convert to Pilot or Core, and use the results as the case study for the product.

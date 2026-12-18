## AI delivery playbook for SMBs (research as of Dec 2026)

Most prices come from vendor pages and third-party blogs that sometimes disagree. Check each vendor's pricing page before you quote a client. Anything marked *estimate* is my inference.

**Shared tools across services:** n8n Cloud costs about $24/mo (Starter, 2.5k executions) or $60/mo (Pro, 10k executions) billed monthly, with unlimited users (https://dupple.com/learn/n8n-pricing). Claude Team and ChatGPT Business both cost $25/seat/mo billed monthly ($20 billed annually), with a 2-seat minimum (https://krater.ai/blog/claude-team-plan-pricing, https://help.openai.com/en/articles/8792828-chatgpt-business-overview).

---

### 1. AI receptionist / missed-call text-back / after-hours answering
- **Stack:**
  - Fastest: Goodcall at about $79–249/mo with unlimited minutes (https://www.cloudtalk.io/blog/goodcall-pricing/).
  - Custom: Retell at roughly $0.13–0.31/min all-in, plus about $2/mo per number (https://www.eesel.ai/blog/retell-ai-pricing).
  - Text-back: GoHighLevel at $97/mo plus $25–75 usage plus A2P carrier fees (https://ecosire.com/blog/gohighlevel-pricing-worth-it-2026). This fits your existing Local Lead Pack.
- **Build:**
  1. Pull 20 real call recordings or notes and list the top 10 call intents.
  2. Write the FAQ, hours, service area and pricing rules.
  3. Build the agent with intake fields and calendar booking.
  4. Set transfer rules with a hold state.
  5. Send an SMS/email summary to the owner after every call.
  6. Register A2P 10DLC.
  7. Run 30+ test calls, then go live after-hours only.
- **Build time:** 3–7 days, mostly waiting on A2P approval (*estimate*).
- **Client provides:** carrier/forwarding access, calendar, FAQ, escalation phone numbers.
- **Failure modes:**
  - Latency and silence cause more broken calls than hallucination does. Transfer success went from 74% to 91% after adding a hold state (https://dev.to/dograh/we-analyzed-10000-voice-ai-calls-the-llm-was-rarely-the-problem-3dod).
  - **Pennsylvania requires all-party consent to record calls.** Disclose both the recording and the AI at the start of every call (https://www.myaifrontdesk.com/blog/ai-call-recording-compliance-pennsylvania-tips/).
  - Unregistered SMS gets silently blocked.
- **ROI:** count missed calls recovered × close rate × average job value, and compare against a receptionist's salary.
- **Market price:** setup $500–1,000, with public guides ranging $1k–9k; monthly $150–2,000 (https://frontdeskreview.com/guides/ai-receptionist-setup-fees-one-time-costs/). Text-back alone sells for about $97/mo plus setup (https://fiverr.com/puba321/text-back-missed-calls-instantly-to-capture-more-leads).

### 2. Email/PDF order & RFQ intake into ERP or accounting
- **Stack:** n8n ($24–60) watching the inbox → Claude API for extraction to JSON (about $10–50/mo at SMB volume, *estimate*) → match to the customer and SKU master → create a draft order in the ERP.
  - Connectors: QuickBooks, NetSuite and Acumatica have APIs. Epicor and Sage often need CSV import or middleware.
  - Parseur is an option if you want a no-code parser: free for 20 pages/mo, paid plans are gated (https://agentdeals.dev/vendor/parseur).
- **Build:**
  1. Collect 50 historical POs with the orders that were actually entered for them.
  2. Define the field schema.
  3. Write the extraction prompt.
  4. Look up SKU and customer against the master list.
  5. Assign a confidence score to each order.
  6. Create **draft** orders and route exceptions to a review queue.
  7. Link every record back to the source PDF.
- **Build time:** 2–4 weeks (*estimate*).
- **Client provides:** sample POs, an ERP sandbox or API user, SKU/customer master list, pricing rules.
- **Failure modes:**
  - Unit-of-measure and SKU mismatches.
  - Auto-posting before the system is trusted. Use the exception-only review model, where matched orders proceed and deviations get flagged (https://news.sap.com/2025/05/serax-reduces-manual-work-sap-business-ai/).
- **ROI:** minutes per order before vs. after, error rate, same-day order rate. A Pennsylvania distributor, ACR, reports 87% less PO processing time (https://machalliance.org/case-studies/acr-amercareroyal-from-8-minutes-to-60-seconds-with-autonomous-b2b-order-processing).
- **Market price:** no public agency pricing found. *Estimate:* $5k–15k setup plus $300–1,000/mo.

### 3. Document collection & chasing for CPA firms
- **Stack:** Configure what the firm already pays for before buying anything new.
  - TaxDome moved to per-client pricing starting at $1,500/yr, with a $200/mo AI add-on (https://www.accountingtoday.com/news/taxdome-switches-from-per-seat-to-per-client-pricing).
  - Financial Cents costs $19–69/user/mo (https://www.capterra.com/p/186837/Financial-Cents/).
  - Content Snare starts around $35/mo (https://taxdome.com/blog/best-content-snare-alternatives).
  - n8n plus Claude can classify uploads and check them against a per-client checklist built from last year's return.
- **Build:**
  1. Build per-client checklists from prior-year data.
  2. Set up a request template.
  3. Schedule reminders on days 3, 7 and 14 by email and SMS.
  4. Classify uploads automatically and tick them off the checklist.
  5. Build a staff dashboard showing missing items.
  6. Add an escalation to a personal call.
- **Build time:** 1–2 weeks. Go live before January.
- **Client provides:** portal admin access, last year's client list and document types.
- **Failure modes:**
  - Tax data falls under GLBA/IRS Pub 4557 safeguards, so keep data inside the portal and don't email PII.
  - Over-reminding annoys clients, so cap the cadence.
- **ROI:** staff hours spent chasing, days to a complete file, returns filed before an extension.
- **Market price:** not found. *Estimate:* $2.5k–6k setup plus $250–500/mo during tax season.

### 4. Website AI chat / lead capture
- **Stack:**
  - Chatbase at $40/mo (Hobby) or $150/mo (Standard); removing its branding costs $300 per agent per year (https://www.costbench.com/software/ai-chatbot-platforms/chatbase/).
  - Intercom Fin at $0.99 per outcome, for clients with support volume (https://www.featurebase.app/blog/fin-ai-pricing).
  - Push leads to the CRM or GoHighLevel through a webhook.
- **Build:**
  1. Crawl the site and add the FAQ, policies and price ranges.
  2. Set scope guardrails, including "I don't know" and a handoff path.
  3. Add a lead form with qualification questions.
  4. Push leads to the CRM and SMS the owner.
  5. Red-team the bot with 40 test questions.
  6. Review transcripts weekly.
- **Build time:** 2–5 days.
- **Client provides:** site access, FAQs, pricing they are willing to disclose.
- **Failure modes:** invented prices or promises. Restrict answers to the provided sources and require the bot to say "a team member will confirm."
- **ROI:** leads captured after hours, cost per lead vs. ads.
- **Market price:** $999–1,950 setup plus $25–99/mo; full-service management runs $1k–2k/mo (https://www.bluehost.com/blog/?p=279147, plus the sources in that roundup).

### 5. Internal knowledge assistant
- **Stack:**
  - Claude Team or ChatGPT Business at $25/seat with Projects or custom GPTs loaded with SOPs. Use Copilot if the client is already on Microsoft 365.
  - Custom retrieval-augmented generation (RAG) only for firms with more than 50 staff.
- **Build:**
  1. Run a doc inventory and delete stale versions.
  2. Organize projects by department.
  3. Write a system prompt that requires citing the source doc.
  4. Load 20 test questions from staff.
  5. Run a 1-hour training session.
  6. Name an owner for doc updates.
- **Build time:** 1–2 weeks.
- **Client provides:** SOPs, a handbook, an admin seat.
- **Failure modes:**
  - Stale documents. Many internal knowledge bases are abandoned within 6–18 months (https://tensoria.fr/en/blog/internal-ai-assistant-cost). Sell quarterly content refreshes to prevent this.
  - Permission leaks, such as HR or payroll docs reaching all staff.
- **ROI:** questions deflected from managers, new-hire ramp time.
- **Market price:** custom RAG builds run $2k to $5k–15k plus $100–500/mo (https://betterway-solutions.pages.dev/blog/rag-system-cost-guide/). *Estimate* for a seat-based setup: $2k–4k.

### 6. Quote/estimate drafting from specs and drawings
- **Stack:**
  - Claude vision plus a rate table in a spreadsheet, producing a draft quote in Word or PDF.
  - For CNC job shops, refer them to Paperless Parts (quote-based pricing) instead of building (https://www.paperlessparts.com/pricing-costing-automation/).
- **Build:**
  1. Collect 10–20 past quotes paired with their RFQs.
  2. Encode the pricing rules.
  3. Extract specs and quantities to JSON, rendering drawings at 150–200 DPI.
  4. Calculate costs deterministically in code, not with the LLM.
  5. Have an estimator review every quote.
  6. Backtest against past jobs.
- **Build time:** 3–6 weeks (*estimate*).
- **Failure modes:**
  - Scanned drawings give low-confidence results.
  - A missed sheet becomes a missing line item.
  - Spec extraction accuracy is reported at about 80–90% (https://www.mastt.com/blogs/ai-in-construction-estimating).
  - Never auto-send a quote.
- **ROI:** quote turnaround in hours, quotes per estimator, win rate.
- **Market price:** not found. *Estimate:* $5k–20k plus $300–800/mo.

### 7. AI readiness assessment + staff training workshop + AI use policy
- **Stack:** an interview template, Claude for synthesis, a policy template, and a slide deck.
- **Build:**
  1. Run a 60–90 minute owner interview.
  2. Run 3–5 short staff interviews.
  3. Map workflows and the hours each one takes.
  4. Score opportunities by value vs. ease.
  5. Write an approved-tool list and an AI use policy.
  6. Deliver a 2-hour hands-on workshop.
  7. Present a 90-day roadmap that ends with your build proposal.
- **Build time:** 1–2 weeks.
- **ROI:** hours identified × loaded wage. Also look for tools the client already owns, such as Copilot or Gemini bundled in existing plans.
- **Market price:**
  - $1,900 starter tier; $7,500–9,500 fixed sprints that include the policy and workshop (https://sagnikbhattacharya.com/blog/ai-readiness-assessment-cost, https://aiagencyplus.com/ai-consultancy/).
  - Basic assessments are around $2k (https://www.theaiconsultingnetwork.com/blog/ai-consulting-small-businesses-cost-how-it-works).

### 8. Review and reputation automations
- **Stack:**
  - GoHighLevel's review-request automation, or RightResponse AI at about $19–44 per location per month (https://g2.com/products/rightresponse-ai/pricing).
  - Trigger requests from job completion in QuickBooks, Jobber or the CRM.
- **Build:**
  1. Set the trigger on job completion.
  2. Send the request by SMS with a direct Google review link.
  3. Follow up once after 3 days.
  4. Draft AI replies, with owner approval for any review of 3 stars or fewer.
  5. Send a monthly report.
- **Build time:** 2–3 days.
- **Failure modes:**
  - Review gating, meaning only asking happy customers, violates Google policy, so ask everyone.
  - Generic, robotic replies.
  - Mentioning protected health or customer details in a reply.
- **ROI:** reviews per month, star average, map-pack rank, calls from Google Business Profile.
- **Market price:** NiceJob from $75/mo and MyReply at $60/mo as retail benchmarks (https://techbullion.com/?p=759215). *Estimate* for agency pricing: $300–500 setup plus $150–300/mo.

---

## Offer ladder (prices are estimates anchored to the sources above)
1. **Entry, "AI Jumpstart": $1,500–2,500 fixed.** Readiness assessment, AI use policy, 2-hour staff workshop, and a 90-day roadmap. Credit 50% toward a build signed within 30 days. A quick-win alternative is missed-call text-back plus review requests at $500 setup and $197/mo.
2. **Core build: $3k–15k one-time.** Pick one of:
   - AI receptionist: $1.5k–3k.
   - Chatbot: $1.5k–2.5k.
   - Knowledge assistant: $2.5k–4k.
   - CPA document chase: $3k–6k.
   - Order intake: $7.5k–15k.
   - Quote drafter: $8k–20k.
   Price the build at roughly 3–6 months of the savings you can show.
3. **Retainer: $300–1,500/mo.** Covers hosting, tool pass-through costs, monitoring, prompt tuning, a monthly ROI report, and one new small automation per quarter. The top tier is "fractional AI lead" at $2k–3k/mo for 5+ workflows.

## Free pilot / shadow-run checklist (aim to convert to paid)
- [ ] **Scope:** one workflow, 2–3 weeks, a written success metric. For example: "≥90% of POs extracted correctly" or "recover ≥10 missed calls."
- [ ] **Baseline first:** current volume, minutes per task, error rate, and missed calls. Get one week of data.
- [ ] **Shadow mode:** the AI runs in parallel and its output goes to a review sheet. Nothing reaches customers or the ERP. For voice, run after-hours only.
- [ ] **Access:** least-privilege accounts or a sandbox, signed NDA and data-handling note, PA recording disclosure, A2P registered.
- [ ] **Daily log:** AI output vs. the human result, with correct/incorrect and the reason for each miss.
- [ ] **Weekly 15-minute check-in:** show the wins and the fixes.
- [ ] **Named champion** on the client side who reviews outputs.
- [ ] **Agree the conversion terms before starting:** "If we hit X by date Y, go-live is $__ setup plus $__/mo. The pilot is credited."
- [ ] **Readout:** a 1-page ROI sheet with hours saved × wage plus revenue recovered, annualized, set against the price. Include real examples of output.
- [ ] **Close at the readout:** send the proposal and payment link on the call, with go-live within 7 days.
- [ ] **Exit cleanly if it misses:** delete data, keep the relationship, and offer the Jumpstart instead.

**Gaps:** I found no public agency pricing for order intake, CPA document chasing, or quote drafting, so those prices are estimates. Vendor prices change often; Synthflow's agency tier reportedly costs $2,000/mo for white-label (https://trillet.ai/blogs/ai-receptionist-white-label-pricing), which makes it a poor fit for a one-person shop.
## Outreach research for Landon (one-person AI automation shop, York PA, sells to SMBs). Sources were checked by web search on 2026-12-18.

**How reliable the numbers are:** Almost every benchmark below comes from a vendor that sells the tool being measured. Vendors also count "reply rate" differently (some divide by emails sent, some by emails delivered). Read the figures as rough guides. I found no Reddit threads; the agency first-client stories come from Skool, the n8n forum, Indie Hackers and dev.to.

### 1. Reply-rate benchmarks by channel
| Channel | Benchmark | Source |
|---|---|---|
| Cold email | 3.43% average; top 25% of senders 5.5%+, top 10% 10.7%+; 58% of replies come from email #1 | https://instantly.ai/cold-email-benchmark-report-2026 |
| | 4.5% average (31M emails, 2025). Small targeted lists (<50 people) get 5.8% vs 2.1% for big blasts | https://hunter.io/the-state-of-cold-email , https://hunter.io/blog/cold-email-2022-vs-2025 |
| | 0.45% when counted strictly against emails sent | https://belkins.io/blog/cold-email-response-rates |
| LinkedIn connect + DM | 28.5% of invites accepted; 10.4% of messages get a reply | https://expandi.io/blog/linkedin-outreach-benchmarks-2026/ |
| | Invite with a personal note: 25.3% accepted, 8.2% reply. Without a note: 27.6% accepted, 5.3% reply | https://belkins.io/blog/linkedin-outreach-study |
| LinkedIn voice notes | About 1.5–2x the reply rate of text, but only as a follow-up, not the first message. Claims of 3x compare against lazy text | https://phantombuster.com/blog/outbound-sales/linkedin-voice-messages-vs-text-follow-ups/ |
| Loom / personal video | Loom's own Intercom case study: +19% replies. Agency anecdotes report 10–22% | https://www.loom.com/customers/intercom , https://prospeo.io/s/video-cold-email |
| Images / GIFs in email | Lower replies: 2.62% with images, 2.25% with GIFs, vs 3% average | https://reply.io/images-gifs-in-cold-emails |
| SMS | 11% reply within 24 hours (SMS vendor's figure for its customers, not cold B2B) | https://salesmessage.com/sms-marketing-statistics-2026 |
| Cold calling | 2.3% of calls lead to a meeting in 2025 (down from 4.82%). Calls reach a person 13–16% of the time | https://www.cognism.com/cold-calling-report-2025 , https://instantly.ai/blog/the-truth-about-b2b-cold-calling-in-2025-statistics-and-success-rates/ |
| Direct mail | About 4.4% response for B2B (from the ANA/DMA report as quoted by others; not checked against the original) | https://focus-digital.co/research/direct-mail-response-rates/ |
| Upwork proposals | 7.45% reply (GigRadar, Dec 2025–Feb 2026). Each bid costs about 12 Connects | https://gigradar.io/blog/upwork-proposal-response-rate |
| RFPs | 45% average win rate, but that's for experienced proposal teams; another study says 39% | https://loopio.com/blog/rfp-statistics-win-rates , https://focus-digital.co/average-proposal-win-rate-by-industry-and-deal-size/ |
| BNI / referrals | BNI says its referrals close 55–62% of the time (its own claim). Other sources: about 26% for referrals vs 2–3% for cold outbound | https://www.bni.com/wp-content/uploads/2023/02/BNI-SHARES-WHY-REFERRALS-ARE-THE-MOST-POWERFUL-WAY-TO-GROW-A-SUCCESSFUL-BUSINESS_2.20.23_Revised-Final.pdf , https://growsurf.com/statistics/b2b-referral-marketing-statistics/ |
| MSP partners | No numbers found. Pax8 (a big IT distributor) now runs a program for IT firms to resell AI services to SMBs; IT firms have been slow to deliver AI themselves | https://www.channele2e.com/news/pax8-wants-msps-to-turn-smb-ai-demand-into-managed-services |

### 2. What AI agencies say landed their first clients
- **Free work for proof, then cold email.** One owner did three free builds for friends and family in exchange for testimonials, then started charging. They sent about 150 cold emails a day, and cold email is still their main source of clients. https://chat.skool.com/ez-business-automation-4735/how-i-got-my-first-clients-for-my-automation-agency
- **First 3 from the personal network.** One builder got their first three clients from people already in their contacts, by posting stories asking for leads. https://www.skool.com/learn-ai/how-to-get-clients-when-starting-out
- **Best clients come from referrals and partnerships.** One founder got most leads from YouTube, but the clients who paid well and stayed came from referrals and partners. https://aicheatcode.substack.com/p/how-i-would-get-my-first-ai-client
- **One niche, one case study, then walk in.** An n8n forum reply: set it up free for the first clinic, then use that case study on the next ones; if they're local, walking in with it beats any email. https://community.n8n.io/t/how-do-you-find-clients-for-ai-agents/326537
- **Fix the offer before the copy.** Poor cold-email results usually come from the offer, not the wording. https://www.skool.com/learn-ai/anyone-doing-cold-email-to-get-clients
- **A paid test with a deadline.** Pick one measurable workflow and sell it as a paid pilot to someone who can approve the result. https://bigideasdb.com/how-to-get-clients-for-ai-automation-agency

### 3. Deliverability on Google Workspace
- **Limits.** Google's cap is 2,000 recipients a day per user, but that's a system limit, not a safe one. Cold-email guides put the safe range at 20–50 a day per inbox. https://knowledge.workspace.google.com/admin/gmail/gmail-sending-limits-in-google-workspace , https://prospeo.io/s/google-workspace-cold-email
- **Separate domain.** Buy 1–2 lookalike domains (e.g. a "getmellott" style variant), each with 2 inboxes. That keeps the main domain safe. https://www.suped.com/email-deliverability/answers/how-to-avoid-gmail-sending-limits-for-cold-outreach
- **Warm-up.** Allow 2–4 weeks before any cold sends, then ramp to about 20 a day per inbox. https://salesforge.ai/blog/email-warmup
- **Authentication.** Set up SPF, DKIM and DMARC (start DMARC at p=none). Keep spam complaints under 0.3%, ideally under 0.1%. https://mxtoolbox.com/c/landing/gmail-and-yahoo-new-dmarc-spam-sender-requirements
- **Bounces.** 5% is too high. Aim for under 2%, or the domains will get burned.
- **Free verification:**
  - Hunter: about 100 checks a month, renews monthly.
  - ZeroBounce: about 100 a month (needs a business email to sign up).
  - Reoon: 20 a day plus 100 at signup, the only one free indefinitely.
  - MillionVerifier: about 100 once; NeverBounce: a small one-time amount, sources disagree.
  - Source: https://hackceleration.com/labs/free/email-verification
  - Free manual checks: confirm the domain has an MX record (`nslookup -type=mx domain`). Prefer a named person found on the website, LinkedIn or Google Business Profile over generic info@ addresses. Drop catch-all and role addresses.
- **Plain text.** Turn off open tracking (the tracking pixel forces HTML). Use 0 links in email #1 and send the demo link only once they reply. Lemlist recommends 0–1 links. https://help.lemlist.com/en/articles/13941647-lemcoach-should-you-track-clicks-and-opens-in-cold-email-campaigns , https://hunter.io/cold-email-guide/email-tracking

### 4. Compliance (not legal advice)
- **CAN-SPAM** covers B2B email; there's no exemption. Each email needs:
  - an honest subject line and sender name;
  - a real postal address (a PO box or mailbox service is fine);
  - a clear way to opt out, honored within 10 business days.
  - Fines run up to about $53k per email. https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- **Federal texting law (TCPA).** Being B2B doesn't exempt you; what counts is the phone number. Texts typed and sent one at a time by hand mostly fall outside the "autodialer" rules after the Supreme Court's *Duguid* decision. The risk is an owner's cell that's also used personally, which brings in do-not-call rules. https://www.kixie.com/sales-blog/b2b-texting/
- **Pennsylvania (biggest change for Landon).** Act 47 of 2026 (SB 992) took effect around October 18–19, 2026. It now explicitly covers text messages, sets up written consent for automated texts, and requires honoring "STOP." Business-to-business exemptions are kept, but I couldn't confirm the B2B exemption covers texts. So in PA, text only owners who've replied, opted in, or published the number for business texting, and never use automated texts. https://natlawreview.com/article/pennsylvania-expands-telemarketing-law-cover-text-messages-ringless-voicemails-and
- **Maryland.** The Stop the Spam Calls Act (in force since January 2024) requires prior written consent for automated calls and texts. Individuals can sue under the state consumer protection law. https://www.kelleydrye.com/viewpoints/blogs/ad-law-access/marylands-new-telemarketing-law-now-in-effect
- **Practical rule:** a manual text sent after a first touch, never as the opener, to a number listed for business use.

### 5. Demos and first offer
- **Demo format.** Don't put GIFs or images in email #1 (Reply.io data). Plain-text email #1 should ask "Want me to show you on your real ___?" Send the live link or a 60–90 second Loom of their own workflow after they reply, or in the follow-up. This matches Landon's 3D-tour results: naming the specific item worked, and the demo link came after interest.
- **First offer.** No controlled study compares these offers. Common advice: free for the first 1–3 clients to get case studies, then a small free diagnostic on sample data, then a paid pilot on live data. Free pilots attract the curious, not committed buyers. https://resources.rework.com/libraries/ai-startup-growth/ai-pilots-to-contracts , https://ciela.ai/blogs/should-you-charge-for-an-ai-automation-discovery-call
- **Recommendation:**
  - Cold email: "Send me 20 of your real missed calls / order emails and I'll run them through the AI and show you the result in 15 minutes." Free, built on their data, no price in writing.
  - Close: a fixed-scope paid pilot of one workflow over 2–3 weeks, priced on the call.
  - Paid workshops: save for chambers and associations.

### Weekly system to land 2–4 clients a month
**Tools, about $85–110 a month:**
- 2 sending domains (about $25 a year) with 4 Workspace inboxes (about $7–8.40 per user per month; check Google's current price);
- Instantly Growth plan, $37.60–47 a month, unlimited warm-up (https://woodpecker.co/blog/instantly-ai-pricing/);
- Reoon and Hunter free tiers for verification;
- free Loom; free LinkedIn.

**Daily, Monday–Friday:**
1. **Email: 60–80 new sends a day** across 4 inboxes, about 20 each, after warm-up.
   - Pick one niche per week (HVAC, dental, law firms, distributors) and 1–2 named problems.
   - Subject names their specific item (e.g. "Your after-hours calls at [Business]").
   - 3 steps: day 1 plain text, no links; day 3 a 1-line bump; day 7 a short "should I close this out?" with a 60-second Loom of something close to their workflow.
   - Expect about 3–5% replies, so roughly 2–4 replies a day.
2. **LinkedIn: 20 invites a day** (under about 100 a week) to the same owners, with a note.
   - Voice note 2–3 days after they accept.
3. **Texting: 5–10 manual texts a day**, only to owners who opened or replied and only to business-listed numbers. Honor STOP.
4. **Upwork: 2 proposals a day** on "AI receptionist / automation" jobs posted within the last hour, with a Loom attached.

**Weekly:**
- One BNI or chamber meeting (York County Economic Alliance, Lancaster chamber).
- One partner meeting with a local IT firm, accountant or QuickBooks/ERP reseller, offering a 15–20% referral fee.

**Funnel math (vendor benchmarks, not tested yet):**
- About 350 new emails a week at 4% gives about 14 replies.
- About 5 meetings a week from 14 replies is aggressive; plan on 3–4.
- 15–20 meetings a month should produce 2–4 pilots.

**Track:** positive replies and meetings booked, not opens. Pause any inbox whose bounce rate goes over 2%.
# Billing SOP (Stripe)

## One-time setup (owner approves; billing monitor executes with Stripe tools)
1. Product: **GBP Management — Core**; Price: **$250.00 USD / month**, recurring. Add GBP/EUR/AUD/CAD prices for international clients.
2. Product: **Profile Rescue Setup**; Price: **$199.00 one-time**.
3. Payment Link for Core (collect email, business name as custom field; allow promotion codes for the founding-client offer).
4. Coupon `FOUNDING199` — $51 off/month, duration 12 months, max 5 redemptions.
5. Settings → Billing: Smart Retries ON; emails for failed payments & expiring cards ON; customer portal ON (update card, view invoices, cancel at period end).

## Rhythm
- **Daily (automated check):** failed payments, new subscriptions, cancellations → `reports/billing/`.
- **Monthly (1st):** MRR reconcile — Stripe active subscriptions vs `clients.csv` active clients. Any mismatch is fixed same day.

## Dunning ladder
| Day | Action |
|---|---|
| 0 | Stripe retries + automatic email |
| 3 | Personal note: "card didn't go through — here's the update link" |
| 7 | Second note; mention work pauses on day 14 |
| 14 | Pause deliverables (`status=paused`), tell client |
| 21 | Recommend cancellation to owner; on cancel, remove our Manager access; client keeps the profile |

Refunds, credits, price changes, cancellations: **owner approval only.**

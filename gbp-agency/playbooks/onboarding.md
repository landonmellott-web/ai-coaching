# Client onboarding (target: live within 5 business days of signing)

1. **Day 0 — Payment.** Client pays via Stripe Payment Link → billing monitor sets `billing_status=active` and `stripe_customer_id` in `clients.csv`.
2. **Day 0 — Welcome email** (client-success) with:
   - What happens next + timeline
   - Intake form (questions in `clients/_template/profile.md`)
   - **Manager access instructions:** Open Google Search or Maps signed in as the profile owner → search your business → "Business Profile settings" (or ⋮ Menu) → **People and access** / **Managers** → Add → enter our agency Google account email → role **Manager**. You stay the Primary Owner; you can remove us anytime.
   - Photo request: 20–30 real photos (exterior w/ signage, interior, team, work samples), shared via a Drive folder link
3. **Day 1–2 — Accept invite**, confirm access, set `manager_access=yes`. Profile not claimed? Help the client claim/verify it under *their* account first (Profile Rescue).
4. **Day 2 — Baseline.** Fill baseline metrics in `profile.md` (screenshot Performance tab).
5. **Day 3–4 — Foundation changeset** → compliance → deploy.
6. **Day 5 — Kickoff summary** email: what we changed, what's pending Google review, what's next.

**Never:** ask for the client's Google password, become Primary Owner, or create a new/duplicate profile for an existing business.

# Add-ons menu

The core $250/mo plan sells the habit. Add-ons raise revenue per client without needing new clients. Only offer an add-on when the data shows the need (see `gbp-growth`).

| Add-on | Price | What we deliver | Who runs it | Status |
|---|---|---|---|---|
| **Rank Grid Report** | Included in core (the differentiator) | Monthly 5×5 local rank heatmap for 2–3 keywords + competitor watch | insights-analyst · `rank_grid.py` | ✅ Built |
| **Review Engine** | +$100/mo | Printed QR counter card + direct link + SMS/email scripts (month 1, included); then we send the review-request texts/emails for every completed job the client logs | builder · `review_kit.py` (kit) + SMS tool (e.g. Twilio) for sends | Kit ✅ built · sending: needs SMS provider |
| **AI Search Visibility Check** | +$50/mo or quarterly $150 | Whether ChatGPT / Gemini / AI Overviews mention the client for "best <niche> in <city>", who they mention instead, and what to fix (reviews, citations, website FAQ) | insights-analyst | ✅ Ready (manual spot check) |
| **Local Site** | $500 one-time + $50/mo hosting | One-page fast site for businesses with no website (services, reviews, map, call button), linked from the GBP | builder + deployer (or the mock-app-builder skill) | Ready |
| **Listings Sync** | +$50/mo | Mirror hours, photos, posts to Apple Business Connect, Bing Places, Facebook | deployer | Manual for now |
| **Profile Rescue** | $199 one-time | Suspended/duplicate/unverified/lost-ownership profiles | client-success + compliance | Ready |
| **Citation Cleanup** | $300 one-time | Fix name/address/phone on the top ~30 directories | builder | Manual |
| **Multi-location** | $200/location/mo for 3+ | Core plan per location + roll-up report | all | Ready |

### Free sales tools (no charge, used to close)
- **Free audit + rank grid**: the sales hook. Red grid next to a competitor's green grid does the talking.
- **Review kit**: give it away on the first call as goodwill. It's cheap to make and it's the client's first win.

### Revenue math
40 clients × $250 = $10k MRR. If 30% take Review Engine and 20% take AI Visibility: 12 × $100 + 8 × $50 = **+$1,600/mo** (≈ +16%) with no new clients.

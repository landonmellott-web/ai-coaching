# New-construction outreach: staging + tours

Two offers, two groups of agents:

| Group | Listing looks like | Offer |
|---|---|---|
| **STAGING** | Finished new build, photos show empty rooms | 4K virtual staging of every room, **$150** |
| **TOURS** | To-be-built / under construction: just an elevation + floor plan | Furnished 3D walkthrough tour, **$1,000, 50% deposit, ready by Tuesday** (price given on the call, not in the first email) |

## What's here

| File | What it is |
|---|---|
| `leads/TOP200.md` | **Start here.** The 200 best agents to call/email today, split STAGING vs TOURS, with phone, email, property, price, days on market |
| `leads/top200.csv` | Same 200 with the ready-made opening line for each and tracking columns (contacted / reply / notes) |
| `leads/agents.csv` | All 623 agents, one row each, with every new-construction listing they have |
| `leads/leads.csv` | All ~1,880 listings, one row each |
| `outreach/PLAYBOOK.md` | Emails, follow-ups, call script, voicemail, texts, and how to find more leads |
| `demo/` | Unbranded builder demo site (also published: https://claude.ai/artifact/LzitkVKu81dmd1Kiy12cag — private until you share it) |
| `leads/raw/`, `leads/merge.py`, `leads/top200.py`, `leads/tools/bright_harvest.py` | Raw research and the scripts that rebuild the lists |

## Today, step by step

1. **Share the demo link**: open it on claude.ai → Share → turn on link sharing. Open it in a private window on your phone to check.
2. **Open `leads/top200.csv`** in Google Sheets or Excel. Work top to bottom.
3. **Before each contact, check Gmail** for that name (skip anyone you've already talked to), and click the `source_url` to eyeball the listing photos:
   - STAGING: make sure the rooms really are empty.
   - TOURS: make sure it's still only an elevation or floor plan.
4. **Text or email first, something they can see.** STAGING: one room from their own listing, staged. TOURS: the demo link plus a short note asking for 15 minutes. Paste the `opener` column into the matching template in `PLAYBOOK.md`. Send in waves of about 20.
5. **Call the same afternoon** (all 200 have a direct number): "Did you get a chance to look at what I sent?" No answer: leave a short voicemail.
   - STAGING closes by reply: they say yes, you invoice $150.
   - TOURS closes in a 15-minute meeting: in person if local, Zoom otherwise. Confirm the $1,000, take the 50% deposit, and promise it by Tuesday.
6. **Mark `contacted` / `reply`** in the sheet. Follow up next day (reply in thread), then day 4, then the day-10 close-out.
7. **When someone says yes:**
   - STAGING: pull the listing photos, stage every room in 4K, deliver within 48h, invoice $150.
   - TOURS: get the floor plan, take a 50% deposit (about $500), build the furnished walkthrough, deliver by Tuesday, collect the balance.
8. **Ask every yes:** "Want me to do your other new-construction listings the same way?" Many of these agents have 5–40 listings.

## Notes on the data

- **Coverage:** PA (York, Lancaster, Lebanon, Harrisburg, Adams, Franklin, Berks, Lehigh, Chester, Montgomery, Bucks, central/NE, western), MD, DE, northern VA and the WV panhandle. Pending, sold, manufactured-home and unnamed-agent listings are excluded.
- **Contacts** come from MLS listing pages (Bright MLS via changevirginia.com, Coldwell Banker listing pages) or agent/brokerage profile pages. Nothing was guessed. `email_type = office` means it's an office inbox: ask for the agent by name.
- **Days on market** = Dec 10, 2026 minus the MLS list date. realtor.com, Zillow and Redfin block automated reading, so spot-check realtor.com before you quote a number on a call. Builder "plan" listings (addresses like "#Savannah" or "Lot 12") can show 1,000+ days because the plan is relisted for years; the email states the exact count.
- **STAGING vs TOURS** comes from the MLS "construction completed" flag and the listing text. Glance at the photos before pitching staging.
- **Builders' in-house agents** (D.R. Horton, NVR/Ryan, Lennar, Toll, DRB and similar) are ranked lower. National builders usually do their own marketing.

# New-Construction Outreach Playbook: two offers, two client groups

| Group | What their listing looks like | What we sell | Price |
|---|---|---|---|
| **STAGING** | New build that's **finished**, but the photos show **empty rooms** | Photoreal **4K virtual staging of every room**, so buyers see how livable it is | **$150 per house** |
| **TOURS** | **To-be-built / pre-construction / under construction**: just an elevation render and a floor plan (or framing photos) | A **furnished 3D walkthrough tour** built from the floor plan, so buyers can walk a house that doesn't exist yet | **About $1,000**, 50% deposit, ready by **Tuesday** |

The angle for both, especially on listings that have sat 30+ days: *"this might be the push it needs to finally sell."*

**Ready to send:** `leads/top200.csv` has a finished email (`email_subject`, `email_body`) and a `text_message` for each of the 200 agents, with their exact days on market already filled in. The templates below are for anyone else.

The `segment` column in `leads/leads.csv` tells you which pitch each lead gets. The `opener` column is a first line already written from their address, price and days on market.

**Demo site:** https://claude.ai/artifact/LzitkVKu81dmd1Kiy12cag (it's private: open it on claude.ai, click Share, turn on link sharing, then test it in a private window). The before/after slider (`#staging`) is the proof for the STAGING group. The furnished plan gallery (`#inside`) is the proof for the TOURS group. For TOURS, also link a real walkable tour from mellottmarketing.com.

---

## Step by step

1. **Make the demo link public.** Share it from claude.ai, or upload `demo/` to mellottmarketing.com. Test it on your phone.
2. **Open `leads/leads.csv`.** Sort by `priority` (A first). Every row has the agent, their listing, the status, and where we found it.
3. **Check Gmail for each name before you send** (standing rule). Skip anyone you've already talked to.
4. **Make the sample before you send.** This is what made the 3D-tour emails work: show them their own house, not a pitch.
   - *To-be-built listing:* take their elevation render and the plan's room list (from the builder's plan page) and generate **one** furnished room, usually the great room or kitchen. It takes about 2 minutes in Higgsfield (gpt_image_2_6, under 1 credit).
   - *Finished-but-empty listing:* take one empty listing photo and stage it, using the prompt below. Use it only in the private email; don't post their photos anywhere.
5. **Send email touch 1** (template below), with the sample attached or linked. Send waves of about 20, morning, Tue–Thu.
6. **Text the same day** if a mobile number is published (most agents' cards show their cell). Agents answer texts far faster than email.
7. **Follow up:** touch 2 the next day as a reply in the same thread, touch 3 on day 4, and a close-out on day 10.
8. **When someone says yes:** STAGING: pull the listing photos, stage every room in 4K, deliver within 48 hours, and invoice $150. TOURS: get the floor plan PDF, build the furnished walkthrough, take a 50% deposit (about $500) up front, deliver by Tuesday, then collect the balance. Then ask: "Want me to do your other listings the same way?"
9. **Track everything** in the `status` / `last_touch` / `notes` columns of `leads.csv`.

### Image prompts (what produced the demo images)
- **From a plan, room doesn't exist yet:**
  > "Photorealistic interior photo of a new-construction {style} {room}, {key features from the plan/spec: ceiling, fireplace, island, flooring}, furnished with {style-appropriate furniture}, warm daylight, real estate photography, wide angle, no people, no text"
- **Staging an empty photo:** upload the photo as a reference image, then:
  > "Virtually stage this exact empty {room}. Keep the room's architecture, camera angle, windows, floors, walls and lighting exactly the same. Add {furniture list}. Photorealistic real estate photography, no people, no text."

### Compliance note to tell agents (it builds trust)
Bright MLS and most MLSs require virtually staged or rendered photos to be **disclosed** as such, e.g. "virtually staged" or "artist rendering" in the photo caption or remarks. Say up front that you'll label every image. Agents worry about this, and saying it first makes you look like a pro.

---

**Who not to pitch:** land-only listings (a lot with no house plan shown, "bring your own builder", raw acreage) aren't tour leads; skip them. Already-built homes are staging leads, not tour leads.

## Emails

These follow the same rules as the builder playbook: one person writing to another, their address in the subject and the first line, short, raw links, no unsubscribe button. Each email has a plain "just tell me" line and your York, PA signature.

### STAGING, touch 1 (finished home, empty photos)
**Subject:** {address}, furnished

Hi {First name},

{opener}

I build furnished 3D tours for homes that don't even exist yet, from nothing but a floor plan. Here's some of that work: mellottmarketing.com

Putting furniture into a house that's already built is the easy part. I can do every room at {address} in photoreal 4K for $150 total, labeled "virtually staged" for the MLS, back to you within two days.

Here's a before/after from a similar new build (drag the slider): {demo link}#staging

If you want it, just reply and I'll pull the photos from the listing. If not, no worries, just let me know.

Landon Mellott
Mellott Marketing · York, PA · 717-430-1030

**Make it hit harder:** stage ONE of their actual listing photos first (2 minutes in Higgsfield) and attach it with the line "I did your living room so you can see it on your actual house." Send it privately only, and don't post it anywhere.

### TOURS, touch 1 (to-be-built / under construction)
**Subject:** Walking through {address}

Hi {First name},

{opener}

I build furnished 3D walkthrough tours from the floor plan. It's literally the Matterport of unfinished homes: buyers walk room to room through a house that isn't built yet. I'm doing these for a barndominium firm and nine other builders right now. Here's my work: mellottmarketing.com, and here's what a plan looks like furnished: {demo link}#inside

If you can send me the floor plan for {address} and a time that works for a quick 15 minutes, I'll have it walkable by Tuesday so you can see it on your own listing. If it's not a fit, just tell me.

**No price in the first TOURS email.** Every builder who got a written price went quiet; the ones held to "let's talk" booked meetings. Give the price on the call: **$1,000, 50% deposit, ready by Tuesday.** Say plainly that it's paid, so nobody thinks the first one is free. Staging keeps its $150 in writing because that's an easy yes.

Landon Mellott
Mellott Marketing · York, PA · 717-430-1030

### TOURS, touch 1, agent or builder rep with several listings
**Subject:** Your {N} new-construction listings

Hi {First name},

I noticed you have {N} new-construction listings, including {address 1} and {address 2}, and buyers only get an elevation and a floor plan on most of them.

I build furnished 3D walkthrough tours from the floor plan. It's literally the Matterport of unfinished homes: buyers walk the house before it's framed. Here's my work: mellottmarketing.com. If several listings share plans, doing them together costs a lot less per listing.

If you send me the plan you'd most like to see, and a time that works to talk, I'll have it ready to show you.

Landon Mellott
Mellott Marketing · York, PA · 717-430-1030

### Follow-ups (both groups)
- **Touch 2, next day, reply in the same thread, no links:** "Hi {Name}, just following up on {address}. If you send me the {photos / floor plan}, I'll have it ready for you by Tuesday. Thanks, Landon"
- **Touch 3, day 4:** a short line plus the demo link: "every room in this started as a flat floor plan / an empty room, same as yours."
- **Touch 4, day 10:** "I'll leave it here for now. If a listing ever comes up where you'd like buyers to see the inside, I'm around. Landon · 717-430-1030"

---

## Phone / text (most agents publish a cell: call it, then text)

**Call script, STAGING (about 30 seconds):**
> "Hi {Name}, this is Landon Mellott, I'm local in York. Quick one: I was looking at your listing at {address}, it's a beautiful build but the photos are all empty rooms. I do 4K virtual staging of every room for $150 flat, and it helps buyers see how livable it is. It's been up about {DOM} days, and this might be the push it needs. Can I text you a before-and-after so you can see it?"

**Call script, TOURS:**
> "Hi {Name}, Landon Mellott in York. I saw your to-be-built listing at {address}. Right now buyers just get the elevation and a floor plan. I build furnished 3D walkthroughs from the floor plan so they can actually walk the house before it's built. About a thousand dollars, ready by Tuesday with a 50% deposit. Can I text you a link to one I've done?"

**Voicemail:** say your name, the address, "$150 to furnish every room in the photos" or "a walkable 3D tour of the floor plan", and "I'll text you an example." Then text it.

**Text after the call or voicemail:**
> "Hi {Name}, Landon Mellott here, re: {address}. Here's the example I mentioned: {demo link}. Happy to do yours, just send the {photos/floor plan}. 717-430-1030"

**Daily rhythm to land 2–3 deals:** email 40–50 leads in the morning (Priority A first), call the A leads that have phones from 11–1 and 4–6, and text right after each voicemail. That's 200 leads in about 4–5 days, or in one long day if you push.

---

## Finding more leads yourself (about 15 minutes a day)

**realtor.com**
1. Search a town, e.g. "York, PA". Under Filters, set **Listing type → New construction**.
2. Under "More filters" → keywords, try `to be built`, `TBB`, `proposed`, `under construction` or `to be constructed`.
3. Open listings that have only 1–3 photos and an elevation drawing. Those are your targets. The listing agent's name and phone are at the bottom.
4. Click the agent's name. Their profile shows all their active listings, so you can count how many are new construction. Three or more makes them an A lead.

**Zillow:** Filters → Home type → check "New construction". Zillow tags "Under construction" and "Pre-construction". Builder community pages show which listing agent or sales rep handles them.

**Redfin:** "More filters" → Property status → "New construction". The keyword search "to be built" works too.

**Facebook:** search posts for `"to be built" York PA`, `"new construction" "coming soon" Lancaster`, and similar. Join local groups like "York County PA Real Estate" and "Lancaster County Homes for Sale". Agents post TBB listings there.

**Builders:** check local builders' "Quick move-in" and "Available homesites" pages. They name the in-house sales rep or the outside listing agent, and those reps are the most responsive contacts (from the 3D-tour campaign).

**Bright MLS public pages / Homes.com:** the same filters work, and they sometimes show the agent's email when realtor.com doesn't.

---

## Economics
- STAGING: about 0.75 Higgsfield credits per room image, then upscale to 4K. Roughly 15–25 credits and 20–30 minutes per house. $150 is an easy yes.
- TOURS: $1,000 per plan, ready by Tuesday with a 50% deposit. Agents with several listings on the same plan get the biggest return.
- Upsell: a staging client who has a to-be-built listing becomes a tour client.

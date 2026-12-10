# New-Construction Interiors: Agent Outreach Playbook

**Offer:** We furnish every room of a new-construction listing for a flat **$100 per house**.
- **Not built yet / under construction:** the listing shows one elevation render. We make photoreal furnished interiors of every room from the floor plan and spec sheet.
- **Finished but empty:** we virtually stage every room from the listing photos.

**Who we're after:** listing agents and builder sales reps with new-construction listings in York, Lancaster, Harrisburg, Adams, Franklin and northern MD. Agents with 3+ new-construction listings come first, because one yes from them means repeat business.

**Demo site (unbranded builder site):** https://claude.ai/artifact/LzitkVKu81dmd1Kiy12cag
It's private right now. Before sending, open it on claude.ai, click Share, and turn on link sharing. Then open it in a private window to make sure it loads.
The same files are in `new-construction-staging/demo/` if you'd rather host it on mellottmarketing.com, e.g. mellottmarketing.com/builder-demo. A domain you own looks better in a cold email.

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
8. **When someone says yes:** get the plan PDF or the listing photos, deliver all rooms within 24–48 hours, and invoice $100 (QuickBooks or a PayPal link). Then ask: "Want me to do the rest of your new-construction listings the same way?"
9. **Track everything** in the `status` / `last_touch` / `notes` columns of `leads.csv`.

### Image prompts (what produced the demo images)
- **From a plan, room doesn't exist yet:**
  > "Photorealistic interior photo of a new-construction {style} {room}, {key features from the plan/spec: ceiling, fireplace, island, flooring}, furnished with {style-appropriate furniture}, warm daylight, real estate photography, wide angle, no people, no text"
- **Staging an empty photo:** upload the photo as a reference image, then:
  > "Virtually stage this exact empty {room}. Keep the room's architecture, camera angle, windows, floors, walls and lighting exactly the same. Add {furniture list}. Photorealistic real estate photography, no people, no text."

### Compliance note to tell agents (it builds trust)
Bright MLS and most MLSs require virtually staged or rendered photos to be **disclosed** as such, e.g. "virtually staged" or "artist rendering" in the photo caption or remarks. Say up front that you'll label every image. Agents worry about this, and saying it first makes you look like a pro.

---

## Emails

House rules carried over from the builder playbook: they should read like one person writing to another, name their actual listing in the subject and first line, stay short, and use clean raw links. No unsubscribe button, but every email carries your York, PA signature and a plain "just tell me" line, which keeps it personal and still CAN-SPAM friendly.

> Note on price: the builder playbook says not to put a price in writing. That rule came from $1k–$5k tour quotes. At $100 the price *is* the hook, since it's below what agents pay a stager for one room, so it goes in the email here.

### Touch 1A: to-be-built / pre-construction listing (only an elevation render)
**Subject:** Inside {street address}

Hi {First name},

I was looking at your listing at {address}. Right now buyers get one drawing of the front and have to guess at the inside.

I make photoreal, furnished interiors for homes that aren't built yet: every room, from the floor plan, so buyers can actually picture living there. I mocked up the {great room} for {address} to show you (attached).

I'll do the whole house for $100, every room, ready for the MLS within two days and labeled as renderings. Here's an example of a full plan done this way: {demo link}

If you send me the floor plan or the builder's spec sheet, I'll get started. And if this isn't useful, just tell me and I won't bug you.

Landon Mellott
Mellott Marketing · York, PA · 717-884-5347

### Touch 1B: under construction (framing / drywall photos, or no interior photos)
**Subject:** {address} before it's finished

Hi {First name},

I saw {address} is under construction. Listings at this stage usually sell on an elevation drawing and a few framing shots, which makes it tough for buyers to commit early.

I turn the floor plan into photoreal, furnished rooms so the listing looks like a finished home today. I did the {kitchen} for {address} as a sample (attached). The whole house is $100, every room, back to you in about two days and labeled as renderings for the MLS.

Here's a full example: {demo link}

Send me the plan and I'll get started. If it's not a fit, no worries, just let me know.

Landon Mellott
Mellott Marketing · York, PA · 717-884-5347

### Touch 1C: finished, but photographed empty
**Subject:** {address}, furnished

Hi {First name},

Congrats on {address}. The house looks great, but empty rooms make it hard for buyers to judge size and layout online.

I took one of your listing photos and virtually staged it so you can see the difference (attached, just for you, I haven't posted it anywhere). I'll do every room in the house for $100, delivered within two days and labeled "virtually staged" for the MLS.

Here's a before/after slider from a similar home: {demo link}#staging

If you'd like the rest done, reply and I'll pull the photos from the listing. If not, no problem.

Landon Mellott
Mellott Marketing · York, PA · 717-884-5347

### Touch 1D: agent with several new-construction listings / builder's sales rep
**Subject:** Your new-construction listings, furnished inside

Hi {First name},

I noticed you're listing {N} new-construction homes, including {address 1} and {address 2}, and most of them show only the elevation.

I make photoreal, furnished interiors from the floor plan for homes that aren't built yet, and I virtually stage the finished ones. Every room, $100 a house, two-day turnaround, labeled for the MLS. I did a sample room for {address 1} (attached), and here's a full plan done this way: {demo link}

If it's useful, send me one plan and I'll do the whole house so you can see it on a real listing.

Landon Mellott
Mellott Marketing · York, PA · 717-884-5347

### Touch 2: next day, reply in the same thread, no links
Hi {First name}, just following up on {address}. If you send me the floor plan, I'll have every room done for you in a couple of days. Thanks, Landon

### Touch 3: day 4
Hi {First name},

One more on {address}. Every room in the example below started as a flat floor plan and an elevation drawing, same as yours: {demo link}

$100 for the whole house, back in two days. Happy to do it whenever a listing comes up that needs it.

Landon

### Touch 4: day 10, close-out
Hi {First name}, I'll leave it here for now. If a new-construction listing ever comes up where you'd like buyers to see the inside, I'm around. Landon · 717-884-5347

---

## Text message (same day as touch 1, only to a published cell number)
> Hi {First name}, this is Landon Mellott in York. I saw your listing at {address}, which only shows the outside right now. I make furnished interior renders of every room from the floor plan, $100 for the whole house. I made a sample of the {room} for you, want me to send it over?

Wait for their yes before sending the image. Asking first gets more replies and keeps it from looking like spam.

## Facebook / Instagram DM (for agents who post "coming soon / to be built")
> Hi {First name}! Saw your post about {address/community}. I make photoreal furnished interiors for homes that aren't built yet, every room, $100 for the house. I'd be happy to show you a sample of one room for this one if you want to see it.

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
- Image cost runs about 0.75 Higgsfield credits per room, so roughly 8–15 credits per house. Your time is about 20–30 minutes per house once you're quick.
- $100 per house is an easy yes. The upsell is agents with several listings ("all 6 for $500") and builders ("every plan in your library").
- Upsell after delivery: the walkable 3D tour of the same plan (mellottmarketing.com). The furnished renders are the doorway to the bigger job.

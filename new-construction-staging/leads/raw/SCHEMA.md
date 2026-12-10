# Lead record schema (JSON array, one object per LISTING)
{
 "agent_name": "", "brokerage": "",
 "email": "",            // ONLY if published on a page you saw. Never guess/construct. Blank if not found.
 "phone": "",            // published office or cell
 "property_address": "", // street + town + state (or community + lot if no street yet)
 "property_type": "",    // e.g. "4bd/2.5ba 2,400 sqft colonial"
 "builder": "",
 "status": "",           // to-be-built | under-construction | completed-unfurnished | new-construction-unclear
 "list_price": "",       // e.g. "$489,900"
 "days_on_market": "",   // number, from realtor.com if visible, else Zillow/Redfin/Homes.com
 "dom_source": "",       // which site the DOM came from
 "list_date": "",        // if shown
 "photo_evidence": "",   // e.g. "1 elevation render, 0 interior photos" / "12 photos, all empty rooms"
 "source_url": "",
 "region": "",
 "agent_nc_listing_count": "" // how many new-construction listings this agent has, if you can tell
}
Rules: only include real people/listings actually seen on a page this session. Never invent. Prefer listings that have been on market 30+ days (stale = best pitch), and agents with multiple NC listings. Skip listings marked pending/under contract/sold.

## TIPS FROM OTHER RESEARCHERS (read these)
- Zillow, Redfin, Homes.com, newhomesource, bhhs.com, longandfoster.com mostly return 403/405. Don't waste time.
- BEST source so far: Bright MLS listings republished on agent/brokerage IDX sites. changevirginia.com (Change Real Estate) shows listing agent, email, phone, list date and refresh date. Also good: weichert.com, c21nm.com, *.realgeeks.com agent sites, elliman.com, small brokerage IDX sites. Search e.g. `"to be built" site:changevirginia.com Lancaster PA` or `"to be built" "listing agent" <town> PA`.
- Days on market = today (2026-12-10) minus list date if DOM isn't shown; note dom_source as "computed from list date (<site>)".

- NEW GOOD SOURCE: coldwellbankerhomes.com city new-homes pages, URL pattern https://www.coldwellbankerhomes.com/pa/<city>/new-homes/ (also /md/, /de/, /va/, /wv/). Show listing agent, brokerage, MLS#, list date, description. Weichert listing pages work but omit agent name.
- We especially want COMPLETED new builds photographed EMPTY (staging segment) as well as to-be-built. Record status precisely.

import json
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
BODY=("I'm in York and I run a review and content service for local spots that are busiest on weekends. Every Google and Facebook review gets a reply in your voice within a day, happy customers get a text asking for a review, and your weekend photos turn into a week of posts and short videos. You send photos from your phone and we handle the rest.\n\n"
 "If you're open to it, send me a time for a quick 15 minutes, or I can stop in some weekend. I'll bring replies already written for your last few reviews so you can see how they sound.")
EXCLUDE={'natalie@wrbg.org','manager@tutonis.com'}  # prior contact in Gmail (Nov 21 2026 pitches)
L={
'liquidherobeer@gmail.com':("Matt, Christian and Josh","Liquid Hero's weekend taproom photos","I came across Liquid Hero. Three owners each wearing a hat, from the kitchen to sales to the brewhouse, doesn't leave a lot of time for posting or answering reviews."),
'info@brownsorchards.com':("there","Brown's Orchards weddings and Christmas bakery","I came across Brown's Orchards. Three generations, a 29,000 square foot market, orchard weddings for 2027 and 2028, and the Christmas bakery is a lot happening every weekend, and most of it never makes it online."),
'info@flinchbaughsorchard.com':("there","Flinchbaugh's pick-your-own season, all year","I came across Flinchbaugh's. Pick-your-own, seasonal events and festivals on 57 acres gives you something new to show every weekend, and the busiest weekends are exactly when nobody has time to post."),
'store@applevalleycreamery.com':("Larry and Sharon","Apple Valley's cows-to-cone story","I came across Apple Valley Creamery. Six generations on the same farm since 1928 is a story people love to share, and it's the kind of thing that should show up in every review reply and post."),
'brett@rangeendgolfclub.com':("Brett","Range End's course and restaurant reviews","I came across Range End. A public course with a restaurant means two sets of reviews coming in every weekend, golfers and diners, and both deserve a reply."),
'mooduckbrewery@gmail.com':("Mike and Kristen","Moo-Duck's homebrew-kit story","I read how Moo-Duck started, with a homebrewing kit Kristen gave Mike. Running the brewhouse and the kitchen yourselves leaves very little time for reviews and posts."),
'martin@thistlefinch.com':("Andrew","Thistle Finch's Saturday crowd","I came across Thistle Finch. The bar and restaurant run noon to 11 on Saturdays, which is a lot of guests leaving reviews and a lot of good photos nobody has time to post."),
'info@zerodaybrewing.com':("Theo","Zeroday's events page","I came across Zeroday. Naming the brewery after your Appalachian Trail hike is a great story, and I noticed the events page still shows late 2023, which tells me posting is the first thing to slip when the taproom is busy."),
'jen@prigelfamilycreamery.com':("Jen","Prigel's Christmas trees and ice cream pies","I came across Prigel Family Creamery. Christmas trees Friday through Sunday and holiday ice cream pies is a lot of weekend traffic, and you're covering catering, events and marketing on top of it."),
'lohrsweborders@gmail.com':("there","Lohr's Orchard reviews and posts","I came across Lohr's Orchard. Family owned since 1928, and the site still says 2020 at the bottom, which tells me the busy seasons don't leave much time for keeping things online up to date."),
'sally@boordy.com':("Sally","Boordy's Saturday music afternoons","I came across Boordy. Music every Saturday afternoon and four generations of the Deford family on the farm gives you something worth posting every single week."),
'info@oldwestminster.com':("there","Old Westminster's weekend reservations","I came across Old Westminster. 'Weekend reservations fill quickly' is a great problem to have, and every one of those weekends brings reviews worth answering and photos worth posting."),
'ben@ploughmancider.com':("Ben","Ploughman's December event run","I came across Ploughman. Cidernalia and the Diamond Anniversary Jam made for a busy December, and events like that are exactly the photos and reviews that bring the next crowd in."),
'market@stritesorchard.com':("Jon and Matt","Strites' next generation at the helm","I came across Strites' Orchard. Taking over the farm as the next generation is a lot on its own, and the market's reviews and posts usually end up last on the list."),
'contact@ashcombe.com':("there","Ashcombe's weekend workshops","I came across Ashcombe. A full calendar of workshops and events through 2027 gives you something to post every weekend, and a lot of reviews to keep up with."),
'winery@nissleywine.com':("Jonas","Nissley's Music in the Vineyards weekends","I came across Nissley Vineyards. Music in the Vineyards brings in big weekend crowds, and every one of those visitors is a review and a photo you could be using."),
'lappcreamery@gmail.com':("there","Lapp Valley's Route 340 cafe","I came across Lapp Valley. Going from homemade ice cream on the farm in 1975 to a Creamery & Cafe on Route 340 is a great story, and the cafe brings a whole new stream of reviews."),
'info@dispensingco.com':("Sarah and Hilary","DipCo's weekend music nights","I came across DipCo. Live local music every weekend makes for great photos and a lot of reviews, and I noticed the homepage still opens with the 'we have now reopened' banner, so I'm guessing online updates are the first thing to slip."),
'info@rachelscreperie.com':("there","Rachel's Sunday morning waitlist","I came across Rachel's. Over 20 years and a waitlist on weekend mornings means a lot of reviews coming in, and every one is a chance to bring that guest back."),
}
d=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/leads-hospitality.json'))
d=d if isinstance(d,list) else d.get('leads',d)
out=[]
for x in d:
    e=x.get('email')
    if not e or e in EXCLUDE: continue
    g,subj,op=L[e]
    out.append(dict(company=x['company'],state=x['state'],segment='hospitality/review-content',to=e,subject=subj,body=f"Hi {g},\n\n{op}\n\n{BODY}\n\n{SIG}",email_type=x.get('email_type'),status='queued'))
json.dump(out,open('queue-hosp.json','w'),indent=1)
print(len(out)); print(out[12]['subject']); print(out[12]['body'])

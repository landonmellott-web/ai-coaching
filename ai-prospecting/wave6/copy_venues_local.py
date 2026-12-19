from venue_common import *
import collections
EXCLUDE={'kel67@verizon.net':'pitched 3D venue staging Nov 20 2026','info@stonegablesestate.com':'Landon was a customer (trail ride Aug 2026)'}
LOCAL=("I build an AI inquiry assistant for wedding venues. When a couple writes in, at 11pm on a Saturday or in the middle of a tour, it answers within minutes as {short}: which of their dates are open, your pricing guide, and a link to book a tour. Then it follows up until they book, and you see every conversation.{vt}\n\n"
 "I'm reaching out to a few other venues around here too, so I'll set it up first for whoever gets back to me first.\n\n"
 "I'm just down the road in York. If you'd like to see it, send me a time and I'll come by for 15 minutes with one already answering as {short}, so you can send it an inquiry yourself.")
VT=" I also build 3D walkthroughs of venues, so couples can walk your space from their couch before they ever visit."
L={
'vignonmanorfarmbill@gmail.com':("Ashley","Vignon Manor Farm","Weekend inquiries at Vignon Manor Farm","I came across Vignon Manor Farm. Weekend inquiries get returned on Mondays and tours run Monday through Thursday, and you're handling social, contracts and inquiries yourself. Saturday night is when couples are writing to venues."),
'mandyhald4@gmail.com':("Melanie","Weddings on Memory Lane","Private showings at Memory Lane","I came across Weddings on Memory Lane. Every private showing starts with the form and a 24 to 48 hour wait, and couples are usually writing to three or four venues that same night."),
'thehummingbirdchateau@gmail.com':("there","the Hummingbird Chateau","Hummingbird Chateau's 48-hour reply window","I came across the Hummingbird Chateau. The form promises a reply within 48 business hours, so a couple who writes in Friday night might not hear back until Tuesday."),
'matthew@thestonemill1792.com':("Matthew","the Stone Mill","Busy weekends at the Stone Mill","I came across the Stone Mill. 'Within 24 hours, or on a busy weekend the next business day' made me smile, and busy weekends are exactly when couples are shopping venues, while you and Michael are running Two Rivers too."),
'melodie@historicacres.com':("Melodie","Historic Acres","Historic Acres inquiries on Mondays and Tuesdays","I came across Historic Acres. The office is closed Mondays and Tuesdays and every visit is by appointment, so anyone who writes in Sunday night waits until Wednesday."),
'markhlynch@gmail.com':("Mark","Walker's and Dulany's Overlook","Walker's and Dulany's inquiries","I came across the Overlooks. Two venues with your own inbox as the contact means every inquiry for both lands with you."),
'events@bentleyfarmsyork.com':("there","Bentley Farms","Bentley Farms tours by appointment","I came across Bentley Farms. Visits are by appointment or open house only, so every couple's first step is waiting on a reply."),
'Valleyrunfarmevents@gmail.com':("there","Valley Run Farm","Valley Run Farm date requests","I came across Valley Run Farm. Couples check the calendar and then request a date, and the request waits on a reply before anything is held."),
'events@melhornmanor.com':("Allory and Jessica","Melhorn Manor","Melhorn Manor tour requests","I came across Melhorn Manor. Couples get to meet the two of you when they visit, and every one of those visits starts with a form or a phone call."),
'angieweddingcoordinator@hickorybridgefarm.com':("Angie","Hickory Bridge Farm","Hickory Bridge Farm wedding inquiries","I came across Hickory Bridge Farm. Tours start with a phone call and the details come once a couple inquires, so every question runs through you."),
'hauserhillevents@gmail.com':("Mindi","Hauser Hill","Hauser Hill date and tour requests","I came across Hauser Hill. Dates, information and tours all go through you as the event coordinator, which is a lot for one inbox in engagement season."),
'reservations@fallentreefarm.com':("there","Fallen Tree Farm","Fallen Tree Farm pricing requests","I came across Fallen Tree Farm. Couples email their date and guest count to get pricing, so every one of them waits on a reply before they know if you fit."),
'ted@threegablesbarn.com':("Ted","Three Gables Barn","Three Gables Barn on Newville Road","I came across Three Gables Barn. With no pricing or dates on the site, every couple has to call or email you just to get started."),
'jennifer@themanoronsawmill.com':("Jen","the Manor on Saw Mill","The barn at Saw Mill Road","I read how you and Rob bought the property in 2021 and renovated the barn yourselves. Running it on top of your day jobs means inquiries come in when you're busy with something else."),
'farm1840events@gmail.com':("there","Farm 1840","Farm 1840 inquiry replies","I came across Farm 1840. The form tells couples you'll respond 'as soon as we are able to,' which is honest, and they're usually writing to other venues the same night."),
'info@warehouse435.com':("there","Warehouse435","Warehouse435 on Willow Street","I came across Warehouse435. Family-owned with an inquiry form and no dates or pricing to look at means every couple waits on a reply."),
'info@bearmill.net':("Mark and Kat","Bear Mill","Bear Mill's pricing pamphlet","I came across Bear Mill. Every pricing pamphlet request is a couple ready to talk, and they're waiting on your team to get in touch."),
'info@stoneridgehollow.com':("there","Stone Ridge Hollow","Stone Ridge Hollow date questions","I came across Stone Ridge Hollow. Couples can read the pricing guide and book a tour, but they still can't see if their date is open without writing in."),
'info@coldsaturdayfarm.com':("there","Cold Saturday Farm","Cold Saturday Farm on Gamber Road","I came across Cold Saturday Farm. With no dates or pricing on the site, every couple starts with the form and waits."),
'info@gramercymansion.com':("there","Gramercy Mansion","Gramercy Mansion wedding dates","I came across Gramercy Mansion. Couples can only call or email to find out about dates and pricing, so every one of them waits on a reply."),
'info@camppuhtok.com':("there","Puh'tok","Puh'tok weddings and the camp inbox","I came across Camp Puh'tok. Weddings share one office inbox with camp and field trips, so a couple's question can sit behind a stack of camp emails."),
'events@linganorewines.com':("there","Linganore","Abisso Hall wedding dates","I came across Linganore. Abisso Hall is a beautiful barn, and couples have to book a tour before they can find out if their date is open."),
'jenn@thebarnatstoneybrooke.com':("Jenn","the Barn at Stoneybrooke","The Barn at Stoneybrooke tour requests","I came across the Barn at Stoneybrooke. Everything starts with 'Schedule a Tour' and an email, with no calendar for couples to check first."),
'alreinhart@comcast.net':("there","the Barn on Oak Lane","Openings at the Barn on Oak Lane","I came across the Barn on Oak Lane. Openings and cancellations go up on Facebook, and everything else comes to your phone and inbox."),
'events@ballyspringinn.com':("there","Bally Spring Inn","Bally Spring Inn pricing guide","I came across Bally Spring Inn. Every pricing guide download is a couple who's interested, and they're waiting to hear from you."),
'events@juniatavalleywinery.com':("there","Juniata Valley Winery","Weddings at Juniata Valley Winery","I came across Juniata Valley Winery. Wedding inquiries come in by email or phone with no dates or pricing online, alongside everything else the winery runs."),
'lwestatespa@gmail.com':("there","Lakewood Estates","Lakewood Estates inquiry replies","I came across Lakewood Estates. The form promises a reply within 24 hours and asks couples to check their spam, which tells me replies are getting lost."),
'info@thefarmhousede.com':("there","the Farmhouse","The Farmhouse on Old Capitol Trail","I came across the Farmhouse. The owners are also the coordinators, so every tour request waits on someone who's busy running a wedding."),
'laura@brittinghamfarms.com':("Laura","Brittingham Farms","Weddings among Brittingham lavender","I came across Brittingham Farms. Couples email you directly to ask about a date or a tour, so every inquiry runs through your inbox."),
'leslie@breckenridgebarn.com':("Leslie","Breckenridge Barn","Breckenridge Barn open-house inquiries","I came across Breckenridge Barn. The virtual tour is a great start, and couples who watch it at night still have to wait to ask about dates or book an appointment."),
'events@cecilcreekfarms.com':("there","Cecil Creek Farm","Weddings at Cecil Creek Farm","I came across Cecil Creek Farm. Wedding questions come in by email and phone while the farm is open Saturday mornings, which is a lot to juggle."),
'sbfarmevents@gmail.com':("there","Sterlingbrook Farm","Sterlingbrook 2027 and 2028 dates","I came across Sterlingbrook Farm. Couples asking about 2027 and 2028 dates fill out the form and wait, with no calendar to check first."),
'patricia@faithlikeamustardseedfarm.com':("Patricia","Faith Like a Mustard Seed Farm","Faith Like a Mustard Seed inquiries","I came across Faith Like a Mustard Seed Farm. Your reviews love you and Karl, and your inbox is the only way for couples to reach you."),
'betsy@thebarnatwillowbrook.com':("Betsy","the Barn at Willow Brook","Willow Brook's email-only inquiries","I came across the Barn at Willow Brook. Email only, phone calls by appointment, and a reply within 24 hours means everything rides on how fast that inbox moves."),
'info@sylvansidefarm.com':("there","Sylvanside Farm","Sylvanside Farm weekend tour requests","I came across Sylvanside Farm. The office is open weekdays, so couples who write in over the weekend wait until Monday."),
'events@thebarnshsv.com':("there","the Barns at Hamilton Station","Wedding dates at Hamilton Station","I came across the Barns at Hamilton Station. Couples looking for an affordable day have no dates to look at online, so every one of them writes in and waits."),
'info@faithbrooke.com':("there","Faithbrooke","Faithbrooke's new chapter","I came across Faithbrooke. Congratulations on taking over in October. Taking on a new venue means a lot of inquiries to keep up with while you settle in."),
'info@barrenridgevineyards.com':("there","Barren Ridge","Barren Ridge orchard-to-vineyard weddings","I came across Barren Ridge. Four generations on the farm, and wedding inquiries go through the same info inbox as everything else."),
}
leads=load('leads-venues.json')
cnt=collections.Counter(x['state'] for x in leads if x['email'] in L)
out=[]
for x in leads:
    e=x['email']
    if e in EXCLUDE: continue
    g,short,subj,op=L[e]
    if x.get('region')=='local_60min':
        vt='' if x.get('has_virtual_tour')=='yes' else VT
        b=LOCAL.format(short=short,vt=vt)
    else:
        area=STATES[x['state']] if cnt[x['state']]>=2 else 'the region'
        b=BODY.format(short=short,area=area)
    out.append(dict(company=x['company'],state=x['state'],segment='venue/'+x.get('region',''),to=e,subject=subj,body=f"Hi {g},\n\n{op}\n\n{b}\n\n{SIG}",email_type=x.get('email_type'),status='queued'))
json.dump(out,open('queue-venues-local.json','w'),indent=1)
print(len(out)); print(out[0]['body'])

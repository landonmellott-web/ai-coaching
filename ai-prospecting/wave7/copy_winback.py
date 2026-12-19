import json
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
EXCLUDE={'rusty@crossfityork.com':'pitched Jul 23 2026','info@iridescencesalon.com':'pitched May 27 2026','info@fontessalon.com':'on Aug 14 2026 lead list'}
FAR=('West Reading','Reading','Towson','Elkridge','Frederick','West Chester','Mars','Export')
def body(sysname,local,kind):
    src=f"from {sysname}" if sysname else "from your booking system"
    b=(f"I run win-back campaigns for owner-run {kind}. We pull everyone {src} who hasn't been back in a while, and send each of them a personal text and email in your voice with a link to book. Within two weeks you see exactly how many came back. It's a one-time project, not another monthly bill.\n\n")
    b+=("I'm local in York. If you're open to it, send me a time for a quick 15 minutes, or I'll stop in. I'll bring a sample of the message written the way you'd say it." if local else
        "If you're open to it, send me a time for a quick 15 minutes. I'll bring a sample of the message written the way you'd say it.")
    return b
# email: (greeting, kind, booking system short name or '', subject, opener)
L={
'lucas@elitefinishautospa.com':("Lucas","detail shops","","Elite Finish ceramic coat check-ins","I came across Elite Finish. 390-plus five-star reviews since 2020 means a lot of coated cars out there, and every one of them is due for a maintenance wash or a re-coat at some point."),
'yorkshotokan@comcast.net':("Sensei Abel","martial arts schools","","Former York Shotokan students","I came across York Shotokan. One of the oldest schools in Central PA, teaching since 1976, means a long list of students who trained with you and drifted away."),
'Pilatescenterofyork@outlook.com':("Denise","Pilates studios","Mindbody","Past reformer clients at Pilates Wellness","I came across Pilates Wellness Center. A lot of your clients come in for rehab, finish their program and stop, even though most of them would come back if someone asked."),
'Lashedoutbysummer@gmail.com':("Summer","lash studios","Vagaro","Lashed Out clients overdue for fills","I came across Lashed Out. Sixteen years of lash clients, and fills lapse fast. Vagaro already has every one of those clients and their last visit date."),
'hotheadzco@yahoo.com':("Susanne and Jamie","salons","GlossGenius","Filling new chairs at Hot Headz","I came across Hot Headz. You're hiring for five roles, and the quickest way to fill new chairs is the clients who've already sat in yours."),
'infomagsandme@gmail.com':("Lindsay","groomers","your booking system","Mags & Me dogs due for grooms","I came across Mags & Me. Grooming by appointment only since 2015 means every dog that hasn't been in for eight weeks or more is a rebook waiting to happen."),
'team@smasyork.com':("Stacy","massage studios","your booking system","Stacy's Massage regulars from last year","I came across Stacy's Massage. You're still on the table yourself and open both weekend days, and there are regulars from last year who'd book again if someone reached out."),
'lashupbeautybar@gmail.com':("Jaxi","lash studios","your booking system","Lash Up clients past their fill date","I came across Lash Up. Ten years of clients since 2016, and most of the site is aimed at new clients with a deposit, while past clients who are overdue for a fill sit in the system."),
'studio8lancaster@gmail.com':("Kate","salons","Mangomint","Studio 8 brides and past guests","I came across Studio 8. You have separate buttons for new clients and brides, and nothing aimed at the guests and bridal parties who've already been in once."),
'salon.717@yahoo.com':("Kellie","salons","GlossGenius","Salon 717 chairs since 2013","I came across Salon 717. 'In your corner since 2013' means thirteen years of people who've sat in your chair, and some of them haven't been back in a while."),
'info@luxelancaster.com':("Nate","salons","Phorest","Luxe guests for the new memberships","I came across Luxe. Two salons since 2008 and a new Memberships page, and guests who've lapsed are usually the fastest to sign up when someone invites them back."),
'info@reimaginebeautypa.com':("Julie","med spas","Mangomint","Reimagine tox clients due again","I came across Reimagine Beauty. Congratulations on the Readers' Choice. Tox clients lapse every three or four months, and a lot of them just need a reminder."),
'theaesthetixlounge717@gmail.com':("Jennifer and Andra","med spas","your booking system","Aesthetix Lounge clients from spring","I came across the Aesthetix Lounge. For a small owner-run practice, the clients who came in last spring and haven't been back are the cheapest bookings you'll get."),
'contact@dragonhandmassage.com':("Abigail","massage studios","","Dragon Hand clients due for bodywork","I came across Dragon Hand. You book by text and work seven days, so a text from you to past clients fits how they already reach you."),
'merakisalonandspa@gmail.com':("Cleopatra","salons","Vagaro","Meraki guests in Gettysburg and Chambersburg","I came across Meraki. Two salons on one Vagaro client list means two locations' worth of guests who haven't been back in a while."),
'jamie@studiosatdowntown.com':("Jamie","yoga studios","Mindbody","Downtown Yoga class-pack regulars","I came across Downtown Yoga. Mindbody already knows every class-pack buyer who went quiet, and most of them meant to come back."),
'info@deepwaterbjjacademy.com':("Cameron and Scott","martial arts schools","your booking system","Former Deep Water students","I came across Deep Water. The free first class and 30-day trial are great for new students, and there's nothing aimed at the former members who already know the mat."),
'holly@bodyandsolehealth.com':("Holly","reflexology studios","","Body & Sole package clients","I came across Body & Sole. Everyone who bought a package of four or six sessions and used it up is the easiest list to bring back."),
'info@ironrootssalon.com':("Crystal","salons","Vagaro","Iron Roots extension clients due","I came across Iron Roots. Extensions need maintenance every six to eight weeks, so every extension client who's past that window is an easy rebook."),
'lawrenceellis9779@icloud.com':("Lawrence","barbershops","Acuity","Signature Studios clients overdue a cut","I came across Signature Studios. Acuity already shows every client who hasn't booked since summer, and most guys just need a nudge."),
'hello@nestmovementstudio.com':("Liz and Nicole","movement studios","your booking system","Nest class packs that ran out","I came across the Nest. Everyone whose five or ten class pack ran out is the natural list for your holiday pack sale."),
'hello@thetonedstudio.com':("Tanya","Pilates studios","your booking system","toned studio's expired class packs","I came across toned. A five-class pack with a 60-day expiration means a steady stream of people whose pack ran out before they rebooked."),
'info@averebeauty.com':("Alyssa","med spas","Square","Avere's 25,000 past clients","I came across Avere. 25,000 clients since 2018 is a huge list, and even a small share of them coming back is a lot of appointments."),
'massage@youarethesun.net':("Sarah","massage studios","your booking system","You Are The Sun regulars","I came across You Are The Sun. With you still doing sessions by appointment only, every regular who's drifted away is a real gap in the week."),
}
d=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/leads-winback.json'));d=d if isinstance(d,list) else d.get('leads',d)
out=[];walk=[]
for x in d:
    e=x.get('email')
    if not e:
        walk.append(x); continue
    if e in EXCLUDE: continue
    g,kind,sysn,subj,op=L[e]
    local=not any(f in (x.get('city') or '') for f in FAR)
    out.append(dict(company=x['company'],state=x.get('state'),segment='winback',to=e,subject=subj,body=f"Hi {g},\n\n{op}\n\n{body(sysn,local,kind)}\n\n{SIG}",email_type=x.get('email_type'),status='queued'))
json.dump(out,open('queue-winback.json','w'),indent=1)
json.dump(walk,open('walkin-winback.json','w'),indent=1)
print(len(out),len(walk)); print(out[4]['body'])

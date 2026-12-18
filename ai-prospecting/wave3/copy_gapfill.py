import json
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
LAW=("I set up an AI intake line for small firms. When nobody can pick up, it answers in the firm's name, gathers the facts of the matter, books the free consultation on your calendar, and sends you a clean intake summary. It never gives legal advice, and anything sensitive gets flagged for an attorney.\n\n"
 "If you're open to it, send me a time for a quick 15 minutes. I'll have it answering as {short} so you can call it yourself first.")
INS=("I set up AI for independent agencies. When nobody can get to the phone, it answers in the agency's name, takes down the quote details or the service request (certificates, ID cards, policy changes), and sends your team a clean summary with a drafted reply ready to check and send. Renewal reminders go out on their own.\n\n"
 "If you're open to it, send me a time for a quick 15 minutes. I'll have it answering as {short} so you can call it yourself first.")
PM=("I set up an AI line for property managers. It picks up maintenance calls and texts when the office is closed, sorts a real emergency from a dripping faucet, dispatches or books it, and sends your team a clean summary with the work order. Leasing inquiries get answered and showings booked the same way.\n\n"
 "If you're open to it, send me a few of last month's after-hours requests and a time for a quick 15 minutes. I'll have it answering as {short} so you can call it and test it yourself first.")
B={'law firm':LAW,'insurance agency':INS,'property management':PM}
# email -> (greeting, short, subject, opener)
L={
"cmarlow@cmarlowlaw.com":("Christina","Marlow Law","Walking through your free consultation calls","I came across Marlow Law. Your homepage offers a free 30-minute consultation, and with one phone line and your own inbox, every new family-law call waits on you."),
"CHU@Carrollcountylawyers.com":("Cynthia","Capriolo & Unglesbee","Walking through the calls you miss in court","I came across Capriolo & Unglesbee. With both partners in court and Paul mediating for Carroll County, I'm guessing a lot of new custody and criminal calls reach the main line when nobody is there to take them."),
"cms@westminsterlawgroup.com":("Christy","Westminster Law Group","Walking through your divorce and custody calls","I came across Westminster Law Group. Every divorce and custody inquiry comes in on one number, and those callers often only work up the nerve to call after hours."),
"tcooklegal@verizon.net":("Tim","your office","Walking through your after-hours calls","I came across your practice. You close at 5 with evening appointments by request, and a DUI or injury call that comes in at 9pm needs an answer before the caller tries the next lawyer."),
"tcm@marshecklaw.com":("Tim","Marsheck Law","Walking through your intake calls","I came across Marsheck Law. Six practice areas on one phone number means everything from an estate plan to a DUI arrest comes through the same line, and you're the one who has to sort it."),
"info@desperlaw.com":("Gary","Desper Law","Walking through your evening and weekend calls","I came across Desper Law Group. You close at 5:30 with limited evenings and Saturdays by appointment, which is right when a lot of family and injury callers finally pick up the phone."),
"info@movahedfisher.com":("Sara","Movahed & Fisher","Walking through your weekend calls","I came across Movahed & Fisher. Your clients for asylum and U-visa cases often can't call during work hours, and the office is closed Saturday and Sunday."),
"molly@harbin-law.com":("Molly","Harbin Law","Walking through your intake calls","I came across Harbin Law. Frederick and Hagerstown share one number and one inbox, in English and Spanish, so a lot of DUI and family calls run through the same desk."),
"info@millerlaw-pc.com":("Steve","Miller Law","Walking through your consultation calls","I came across Miller Law Firm. Emergency guardianship and Medicaid calls usually come from a worried family member in the middle of a crisis, and those don't wait for business hours."),
"adlitem@pa.net":("Greg","your office","Walking through your free consultation calls","I came across your practice. You offer free consultations to come in and discuss the case, and as a solo attorney, every call during a hearing goes to voicemail."),
"lillie_pricewesley@hotmail.com":("Ms. Wesley","your office","Walking through your consultation calls","I came across your practice. 'Schedule your free consultation today' is the main ask on your site, and evenings and weekends are by appointment only, so the late callers wait."),
"treitz@bowmansgrp.com":("Tyler","Bowman's","Walking through your quote requests","I came across Bowman's Insurance Group. A hundred years and 98% retention is a real track record, and all those city pages from Hershey to Lancaster send every new quote to one number and one inbox."),
"brent.simpson@kreidersmithins.com":("Brent","Kreider & Smith","Walking through your afternoon calls","I came across Kreider & Smith. Your contact page lists office hours of 9 to noon on weekdays, so every afternoon call about a quote or a claim goes unanswered until the next morning."),
"pzajac@patuxentinsurance.com":("Paul","Patuxent","Walking through your quote and service requests","I came across Patuxent Insurance Group. Commercial and benefits clients across five states means a steady flow of certificate and change requests, and every one of them is someone's afternoon."),
"info@ncins.net":("there","Northern Chesapeake","Walking through your after-hours calls","I came across Northern Chesapeake Insurance. Your blog is bringing in Harford County home and auto leads, and with weekends closed, the ones who call Saturday morning wait until Monday."),
"info@wesinsurance.com":("there","Wessel Insurance","Walking through your weekend calls","I came across Wessel Insurance. Weekdays 9 to 5 with weekends by appointment means a Saturday quote request from a new homeowner waits until Monday."),
"info@insurancefirstinc.com":("Mitchell","Insurance First","Walking through your receptionist line","I came across Insurance First. You have a receptionist line plus a direct line for each account manager, so a lot of calls come in when the right person is already on another one."),
"don@tcaprop.com":("Don","TCA","Walking through your after-hours calls","I came across TCA Property Management. You sell 'someone actually answers the phone during regular business hours,' which is a great promise. I'd like to show you how to keep it after 5 too."),
"rickhutchins99@gmail.com":("Rick","Hutchins Property Management","Walking through your showing and maintenance emails","I came across Hutchins Property Management. Tenants email Debbie to see a property or request maintenance, and owners email you, so every request runs through two personal inboxes."),
"info@utzpm.com":("Jenni","UTZ","Walking through your three phone lines","I came across UTZ Property Management. Callers have to pick between the main and emergency line, the HOA line and the showings line, and a lot of them pick the wrong one."),
"angela@propropertyservices.com":("Angela","Professional Property Services","Walking through your after-hours calls","I came across Professional Property Services. Office hours are 9 to 5 with a separate emergency line, so someone on your team carries that phone every night and weekend."),
"Keith.Stains@pmpbiz.com":("Keith","PMP","Walking through your business-hours line","I came across Property Management People. Five offices from Frederick to Winchester share one 9-to-5 line, so every association call after 5 waits."),
"Info@shamrockpropertymanagement.net":("there","Shamrock","Walking through your after-hours emergency calls","I came across Shamrock Property Management. After-hours emergencies go to an outside contractor, so the calls that aren't real emergencies still wake somebody up, and you don't see a summary until morning."),
"sterling@sterlingpmi.com":("Mike","Sterling","Walking through your showing requests","I came across Sterling Property Management. Showings in Carlisle and Shippensburg start with a web form and office staff by appointment, so a renter browsing at night waits a day to hear back."),
"amanda@waymarkpropertymanagement.com":("Amanda","Waymark","Walking through your evening and weekend calls","I came across Waymark Property Management. You're hiring a property manager and a maintenance tech for evenings and weekends as needed, which tells me the calls are already outrunning the team."),
"mplrentals725@gmail.com":("Michael","MPL Rentals","Walking through your 24/7 tenant hotline","I came across MPL Rentals. 350+ units with a 24/7 tenant hotline means somebody's phone is always on, and most night calls aren't real emergencies."),
"clavispropertymanagement@gmail.com":("there","Clavis","Walking through your owner and tenant calls","I came across Clavis Property Management. Rentals plus HOAs and condos from Harrisburg to Lebanon all run through one inbox, so a lot of very different requests land in the same place."),
}
d=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/leads-gapfill.json'))
out=[]
for x in d:
    e=x.get('email')
    if e in L:
        g,short,subj,op=L[e]
        body=f"Hi {g},\n\n{op}\n\n"+B[x['segment']].format(short=short)+"\n\n"+SIG
        out.append(dict(company=x['company'],city=x.get('city'),state=x.get('state'),segment=x['segment'],to=e,subject=subj,body=body,email_type=x.get('email_type')))
print(len(out))
json.dump(out,open('drafts-gapfill.json','w'),indent=1)
q=json.load(open('queue.json'))
have={y['to'].lower() for y in q}
owner=[o for o in out if o['email_type'] in('owner','named') and o['to'].lower() not in have]
gen=[o for o in out if o['email_type']=='generic' and o['to'].lower() not in have]
# owner ones after law block (first 15), generics at end
q=q[:15]+owner+q[15:]+gen
json.dump(q,open('queue.json','w'),indent=1); print('queue',len(q))
print(out[12]['body'])

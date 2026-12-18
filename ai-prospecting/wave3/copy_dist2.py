import json
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
BODY=("I set up AI that handles the orders that come in by email, PDF or fax. It reads each one, matches the part numbers to your catalog, flags anything off like a price or a quantity, and has the order staged in your system for a rep to approve. Nobody retypes anything, and nothing goes through without a person checking it.\n\n"
 "If you're open to it, send me a handful of last month's orders (names blacked out is fine) and a time for a quick 15 minutes. I'll run them through so you can see it on your own orders first.")
L={
0:("there","Walking through your emailed orders","I came across Fessenden Hall. Your About page says orders come in by phone, email or fax, with more than a dozen customer service reps handling them across Pennsauken, Lancaster and Dover. That's a lot of retyping."),
1:("Steve","Walking through your uploaded POs","I came across RG Group's 'upload your purchase order' link. Every PO that comes in that way is a file someone on your team has to open and key in by hand."),
2:("Rick","Walking through your order inbox after the Lancaster deal","I came across Lubker's acquisition of Fastening Products of Lancaster. Congratulations. All of those customers' orders now land on your West Chester desk, on top of what Sean's team already handles."),
3:("Dennis","Walking through your order entry","I came across C.H. Reed's opening for an inside sales and customer service rep with order-entry experience. Before you fill that seat, I'd like to show you how much of the order entry can come off that desk entirely."),
4:("Gene","Walking through your customer service orders","I came across Premiere Building Products. You're hiring two customer service reps in Gordonville right now, which tells me the orders are coming in faster than the team can key them."),
5:("there","Walking through your customerservice@ orders","I came across John Gross & Company. You have an order-entry portal, and plenty of your foodservice customers still send orders to customerservice@ or call them in, so somebody types those up every morning."),
6:("Steve","Walking through your online sales inbox","I came across Fromm Electric. As VP of Information Systems & Strategy, I figured you'd be the right person to show this to. Every order that lands in onlinesales@ instead of the web store gets typed in by hand."),
7:("Gus","Walking through the orders outside your portal","I came across Kast Distributors. You already have an OMSI order portal, which puts you ahead of most broadliners. The orders from customers who won't use it still come in by phone and email, and someone types them up."),
8:("Aldo","Walking through your 9AM order rush","I came across Wharton Hardware. 'Order by 9AM, delivered same day' is a great promise, and it means every morning a pile of emailed and faxed orders has to be keyed in fast."),
10:("Trent","Walking through your info@ and fax orders","I came across PennAir. Everything routes to one info@ inbox and a fax line, so every order and quote request someone sends has to be read and keyed in by your team."),
11:("Larry","Walking through your daily route orders","I came across Balford Farms. A daily dairy route means a fresh stack of orders every single day, and the ones that come in by email or phone all get typed up by hand."),
13:("there","Walking through your bulk orders","I came across Associated Fasteners' Bulk Quick Order page. The bulk orders that come into sales@ as a spreadsheet or PDF instead still have to be keyed in line by line."),
14:("Rashaan","Walking through your order inbox","I came across Royal Paper. Your own email is the company inbox on the contact page, so every order and inquiry lands with you first."),
17:("Rick","Walking through your route reorders","I came across Fisher & Thompson. Running one of the biggest route divisions in Pennsylvania means a steady stream of reorders through info@ and the phone, and every one gets typed in."),
}
d=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/leads-distributors-2.json'))
out=[]
for i,(g,subj,op) in L.items():
    x=d[i]
    out.append(dict(company=x['company'],city=x.get('city'),state=x.get('state'),segment='distributor',to=x['email'],subject=subj,body=f"Hi {g},\n\n{op}\n\n{BODY}\n\n{SIG}",email_type=x.get('email_type')))
json.dump(out,open('drafts-dist2.json','w'),indent=1)
q=json.load(open('queue.json')); have={y['to'].lower() for y in q}
q+= [o for o in out if o['to'].lower() not in have]
json.dump(q,open('queue.json','w'),indent=1); print(len(out),'queue',len(q))

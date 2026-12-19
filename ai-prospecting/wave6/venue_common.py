import json,collections
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
BODY=("I build an AI inquiry assistant for wedding venues. When a couple writes in, at 11pm on a Saturday or in the middle of a tour, it answers within minutes as {short}: which of their dates are open, your pricing guide, and a link to book a tour. Then it follows up until they book, and you see every conversation.\n\n"
 "I'm reaching out to a few other venues in {area} too, so I'll set it up first for whoever gets back to me first.\n\n"
 "If you'd like to see it, send me a time for a quick 15 minutes. I'll have one answering as {short} so you can send it an inquiry yourself first.")
STATES={'MI':'Michigan','IN':'Indiana','IL':'Illinois','WI':'Wisconsin','TX':'Texas','CO':'Colorado','GA':'Georgia','PA':'Pennsylvania','MD':'Maryland','DE':'Delaware','NJ':'New Jersey','VA':'Virginia','NY':'New York','CT':'Connecticut','MA':'Massachusetts','RI':'Rhode Island','NH':'New Hampshire','VT':'Vermont','ME':'Maine','OH':'Ohio','WV':'West Virginia','KY':'Kentucky','TN':'Tennessee','NC':'North Carolina','SC':'South Carolina'}
def load(f):
    d=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/'+f));return d if isinstance(d,list) else d.get('leads',d)
def build(leads,L,region,outfile):
    cnt=collections.Counter(x['state'] for x in leads if x['email'] in L)
    out=[]
    for x in leads:
        if x['email'] not in L: continue
        g,short,subj,op=L[x['email']]
        area=STATES.get(x['state'],x['state']) if cnt[x['state']]>=2 else region
        body=f"Hi {g},\n\n{op}\n\n"+BODY.format(short=short,area=area)+"\n\n"+SIG
        out.append(dict(company=x['company'],state=x['state'],segment='venue',to=x['email'],subject=subj,body=body,email_type=x.get('email_type'),status='queued'))
    json.dump(out,open(outfile,'w'),indent=1); return out

import json
SIG="Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"
INS=("I set up AI for independent agencies. It reads incoming quote requests and service emails (certificates, ID cards, policy changes), pulls the details out, and drafts the reply for your CSR to check and send. Renewal reminders and follow-ups go out on their own.\n\n"
 "If you're open to it, send me a handful of last week's service emails or quote requests (names blacked out is fine) and a time for a quick 15 minutes. I'll run them through so you can see it on your own work first.")
MFG=("I set up AI that drafts quote replies from emailed RFQs. It reads the email and the drawing package, pulls material, quantities and specs, applies your own rate rules, and has a draft quote waiting for your estimator to check. Nothing goes out without a person approving it.\n\n"
 "If you're open to it, send me 3 or 4 past RFQs with the quotes you sent back and a time for a quick 15 minutes. I'll run them through so you can see it on your own jobs first.")
AI=("Before you fill that seat, one thought: I do that work as an outside contractor. I map the workflows, build the automations on the tools you already use, train your team, and stay on to keep it running. It's a fixed-scope project plus a monthly retainer, well under a full salary, and we can start in days instead of months.\n\n"
 "If it's worth a look, send me the two workflows you'd want handled first and a time for a quick 15 minutes. I'll come with a plan for those.")
L={
('ins',0):("Bill","Walking through your service emails at McCool","I came across McCool Insurance. Three offices across Cecil and Harford means the same certificate, ID card and policy-change emails coming in three times over, and your team rekeys them by hand."),
('ins',1):("Frank","Walking through your quote requests","I came across Lebherz Insurance. 'Start a Quote in Minutes' and call-or-text is a great promise for small commercial, and the work after the form comes in is what makes it hard to keep."),
('ins',2):("Andrew","Walking through your online forms at Valley Agency","I came across Valley Agency's online forms, from the workers' comp quote form to the hotel guest incident report. Every one of those lands in an inbox and gets typed into your system by hand."),
('ins',3):("Aaron","Walking through your quote requests at Bagnall Shaw","I came across Bagnall Shaw. Being the largest Spanish-speaking agency in central PA and shopping every carrier means double the intake, in two languages, for every quote."),
('ins',4):("Enza","Walking through your service emails at Good Apple","I came across Good Apple Insurance. Fifteen years in York and open Saturday mornings tells me you're the one keeping up with the inbox, even on weekends."),
('ins',5):("there","Walking through your trucking quote requests","I came across Eckenroth Insurance. Commercial trucking submissions come with a lot of driver and vehicle data to retype, and a new generation joining the agency is a good time to take that off the desk."),
('ins',6):("Peter","Walking through your quote requests at Hoaster Gebhard","I came across Hoaster Gebhard. Your staffing-agency insurance program alone means a steady flow of submissions and certificate requests for a team of about a dozen."),
('ins',7):("Rick","Walking through your service emails at Gerety","I came across Gerety Insurance. 500+ five-star reviews and Best of Harford two years running means a lot of happy clients, and a lot of service emails to keep that up with a lean team."),
('ins',9):("Dave","Walking through your service emails at Barnes-Bollinger","I came across Barnes-Bollinger. 'You'll know us by name, not an 800 number' is a great line, and keeping it up means your people answer every certificate and policy-change email themselves."),
('ins',11):("Jim","Walking through your service requests at Kirby","I came across Kirby Insurance. You have your own client app, so you clearly care about service speed, and behind it someone still handles every certificate and policy-change request."),
('ins',12):("there","Walking through your online service center","I came across J.E. Schenk & Associates. Your online service center takes ID card, certificate and policy-change requests, and each one still has to be read and handled by someone on your team."),
('ins',13):("Colin","Walking through your service emails at Myers & Bell","I came across Myers & Bell. Taking over an agency your family started in 1980 and growing it means you know exactly how much of the day goes to retyping and answering the same service emails."),
('ins',14):("Daniel","Walking through your commercial quote requests","I came across JPI Insurance. You're hiring a commercial account executive, and a good share of that job is intake and service email that AI can take off the desk before they start."),
('ins',15):("David","Walking through your service emails at Bubb","I came across Harry L. Bubb Associates, just down the road from me. Three offices and 15 people across Shrewsbury, Red Lion and Hanover means a lot of certificate, ID card and policy-change emails to keep up with."),
('mfg',0):("Katerina","Walking through your RFQs at Delaware Metals","I came across Delaware Metals. Quoting tight-tolerance aerospace, medical and defense work for 24 CNC machines with a small team means every RFQ waits on the same few people."),
('mfg',1):("Todd","Walking through your quote requests at D.L. Martin","I came across D.L. Martin. Your quote form takes file attachments and links, and I didn't see a dedicated estimator, so I'm guessing RFQs land on people who already have other jobs."),
('mfg',2):("Sheldon","Walking through your RFQs at Smucker Laser","I came across Smucker Laser's quote form. It accepts everything from DXF to SolidWorks assemblies, and three project managers price all of it by hand."),
('mfg',3):("Scott","Walking through your bid requests","I came across First State Fabrication. Bidding structural steel, stairs and railings off GC plan sets is takeoff-heavy work, and you redo it for every bid."),
('mfg',4):("David","Walking through your RFQs at Motive","I came across Motive Machine Works. Your inbox is the only one on the site, so every RFQ lands on you, and you're the estimator on top of running the shop."),
('mfg',5):("Jeff","Walking through your quote requests at Abbottstown","I came across Abbottstown Industries, just up the road from me. You cover design and sales yourself, so every quote request waits on you."),
('mfg',6):("Doug","Walking through your estimate requests","I came across Van Industries. Your estimate form says every request goes straight to your inbox, so every estimate waits on you."),
('mfg',7):("Baron","Walking through your RFQs at Micro Facture","I came across Micro Facture. 'Send us your drawing package, RFQ, or production requirements' means a lot of packages to read before anyone can put a number on a job."),
('mfg',8):("there","Walking through your RFQs at Delta","I came across Delta Machine & Tool. You promise a response within one business day on every RFQ, and with up to 10 drawing files per request, that's a lot to turn around."),
('mfg',9):("there","Walking through your quote requests at Hillside","I came across Hillside Custom Machining. Job-shop parts one day and custom automation the next means no two quotes look alike, and every one starts from scratch."),
('mfg',10):("there","Walking through your quote requests at YC Precision","I came across YC Precision, just across town from me. Build-to-print sheet metal for military, elevator and HVAC customers means a steady stream of flat patterns and RFQs to price."),
('mfg',11):("there","Walking through your quote requests at Ephrata Precision","I came across Ephrata Precision Parts. You quote machined parts and cast urethane on two different sets of rates, which is a lot of rules for one person to keep straight."),
('mfg',13):("there","Walking through your quote requests at Henry Molded","I came across Henry Molded Products. Every custom roll cradle or corner cushion quote starts with someone reading a request and working out the price by hand."),
('ai',1):("Orlando","Your AI Integration Specialist opening","I saw De Castroverde Law Group is hiring an AI Integration Specialist to bring AI into your existing systems and roll it out to your staff."),
('ai',4):("Jay","Your AI & Data Operations Specialist opening","I saw Gosalia is hiring an AI & Data Operations Specialist to automate workflows in Power Automate and look at AI for estimating, project management and accounting."),
('ai',6):("Tom","The AI & Automation Specialist role","I saw Hexa posted, then pulled, an AI & Automation Specialist role to cut manual work across leasing, applications, resident support and delinquency."),
('ai',9):("Dianna","Your Accounting Workflow & AI Automation opening","I saw ProfitLine is looking for an Accounting Workflow & AI Automation Specialist to streamline client accounting in QuickBooks Online and train your staff."),
('ai',10):("Mr. Konare","Your AI Automation Engineer opening","I saw Konare Law is hiring an AI Automation Engineer to handle intake, document generation, filings, deadline tracking, billing and client communication. I'm just up the road in York."),
('ai',15):("Andrew","Your AI & Business Process Automation role","I saw SENS is hiring a Principal AI & Business Process Automation Engineer to roll out AI-driven workflows across the company."),
('ai',16):("Jesse","Your Business Automation Specialist opening","I saw Park Place is hiring a Business Automation Specialist to run HubSpot workflows, reporting and the integrations between your lending apps."),
}
F={'ins':'leads-insurance.json','mfg':'leads-manufacturers.json','ai':'leads-ai-hiring.json'}
B={'ins':INS,'mfg':MFG,'ai':AI}
out=[]
for (f,i),(g,subj,op) in L.items():
    x=json.load(open('/home/user/ai-coaching/ai-prospecting/research/national/'+F[f]))[i]
    body=f"Hi {g},\n\n{op}\n\n{B[f]}\n\n{SIG}"
    out.append(dict(company=x['company'],city=x.get('city'),state=x.get('state'),segment=x['segment'],to=x['email'],subject=subj,body=body,email_type=x.get('email_type')))
json.dump(out,open('/home/user/ai-coaching/ai-prospecting/wave3/drafts-ins-mfg-ai.json','w'),indent=1)
print(len(out)); print(out[-3]['body'])

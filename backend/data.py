def R(f,op,v,text,hard=True): return dict(field=f,op=op,value=v,text=text,hard=hard)
def S(id,name,cat,desc,kw,rules,req,opt,steps,fees,time,src,url,mistakes,schemes):
    return dict(id=id,name=name,category=cat,description=desc,keywords=kw,rules=rules,required_documents=req,optional_documents=opt,steps=steps,fees=fees,processing_time=time,source_name=src,source_url=url,apply_link=url,common_mistakes=mistakes,schemes=schemes)
Q={"age":("Your age in years","number"),"income":("Annual family income (₹)","number"),"student":("Are you currently studying in a recognised institution?","bool"),
"tn":("Are you a resident of Tamil Nadu?","bool"),"citizen":("Are you an Indian citizen?","bool"),"marks":("Marks in last exam (%)","number"),
"address_proof":("Do you have valid proof of your current address?","bool"),"registered":("Are you already registered as a voter anywhere?","bool")}
C=R("citizen","eq",True,"Must be an Indian citizen")
SERVICES=[
S("scholarship","Student Scholarship (Tamil Nadu / NSP)","Education","Financial aid for students through central (NSP) and Tamil Nadu schemes.",["scholarship","nsp","tuition","study aid","student"],
 [C,R("student","eq",True,"Must be a current student"),R("tn","eq",True,"Tamil Nadu schemes need TN residency"),R("income","le",250000,"Family income up to ₹2.5 lakh (limit differs by scheme)"),R("marks","ge",50,"At least 50% in last exam (usual merit criterion)",False)],
 ["Aadhaar card","Bank passbook (Aadhaar-linked)","Previous year mark sheet","Income certificate","Community certificate","Bonafide student certificate","Passport-size photo"],["First graduate certificate","Disability certificate","Fee receipt"],
 ["Identify the scheme that matches your class and community","Register on NSP (complete OTR) or the TN UMIS portal through your institution","Fill the application and enter bank details","Upload documents","Submit and give a copy to your institution for verification","Track status on the portal"],
 "No application fee.","Usually 2 to 6 months, after institute and department verification.","National Scholarship Portal","https://scholarships.gov.in",
 ["Bank account not Aadhaar-seeded","Name differs between Aadhaar and mark sheet","Missing the scheme deadline","Expired income certificate"],
 ["NSP Central Sector / Post-Matric schemes (scholarships.gov.in)","Tamil Nadu Post-Matric scholarship for BC/MBC/DNC and SC/ST students (via institution / umis.tn.gov.in)"]),
S("passport","Passport - Fresh Application","Identity & Travel","First-time Indian passport through Passport Seva.",["passport","travel abroad"],
 [C,R("address_proof","eq",True,"Valid present address proof is needed")],
 ["Proof of date of birth","Proof of present address","Aadhaar card"],["10th mark sheet (Non-ECR proof)","PAN card","Voter ID"],
 ["Register on Passport Seva","Fill the fresh passport form","Pay the fee and book a Passport Seva Kendra appointment","Visit the PSK with original documents","Complete police verification","Receive the passport by post"],
 "About ₹1,500 (adult, 36 pages, normal); Tatkaal costs more. Minors pay less.","About 30 to 45 days normal; police verification can extend it.","Passport Seva, Ministry of External Affairs","https://www.passportindia.gov.in",
 ["Details not matching across documents","Using unofficial agent websites","Not carrying originals","Hiding a previous passport or pending case"],["Fresh passport (Normal)","Fresh passport (Tatkaal)"]),
S("licence","Driving Licence - Learner's Licence","Transport","Learner's licence, the first step to a driving licence.",["driving","licence","license","learner","llr","bike","car"],
 [R("age","ge",16,"At least 16 (gearless two-wheeler up to 50cc, with parental consent); 18 for other vehicles"),R("age","ge",18,"18 or older for geared two-wheelers and cars",False),R("address_proof","eq",True,"Valid address proof is needed")],
 ["Proof of age","Proof of address","Aadhaar card","Passport-size photo"],["Form 1A medical certificate (age 40+ or transport)","Parental consent (under 18)"],
 ["Open Sarathi and choose Tamil Nadu","Apply for Learner's Licence and fill the form","Upload documents, photo and signature","Pay the fee and book a slot","Take the road-safety test","Download the learner's licence; practise with L plates"],
 "Roughly ₹150 per vehicle class plus ₹50 test fee.","Often the same day after passing the test. Valid 6 months.","Sarathi Parivahan, Ministry of Road Transport","https://sarathi.parivahan.gov.in",
 ["Choosing the wrong vehicle class","Unclear photo or signature","Driving without a supervisor or L board"],["Learner's licence: two-wheeler","Learner's licence: light motor vehicle"]),
S("voter","Voter ID - New Registration","Elections","Enrol as an elector using Form 6.",["voter","vote","election","epic","form 6"],
 [C,R("age","ge",18,"18 on the qualifying date (17+ may apply in advance)"),R("registered","eq",False,"Must not already be registered (use Form 8 to shift)")],
 ["Passport-size photo","Proof of age","Proof of address"],["Aadhaar card","Family member's EPIC number"],
 ["Sign up on the ECI Voters' Service Portal","Fill Form 6","Upload photo and documents","Submit and note the reference number","Cooperate with BLO field verification","Download e-EPIC once approved"],
 "Free.","Usually 2 to 6 weeks; longer during roll revision.","Election Commission of India","https://voters.eci.gov.in",
 ["Registering twice","Choosing the wrong assembly constituency","Blurry photo"],["Form 6: new elector"]),
S("income","Income Certificate (Tamil Nadu e-Sevai)","Certificates","Revenue Department certificate of annual family income.",["income certificate","income","e-sevai","esevai"],
 [R("tn","eq",True,"Must reside in Tamil Nadu"),R("address_proof","eq",True,"Valid address proof is needed")],
 ["Applicant photo","Family / ration card","Aadhaar card","Proof of address","Salary slip or self-declaration of income"],["Income tax return","PAN card"],
 ["Register on TN e-Sevai (get a CAN number) or visit an e-Sevai centre","Choose Revenue Department, Income Certificate","Fill details and upload documents","Pay the service charge","VAO and Revenue Inspector verify","Download the signed certificate"],
 "About ₹60 service charge.","About 7 to 15 working days.","Tamil Nadu e-Sevai","https://www.tnesevai.tn.gov.in",
 ["Declaring income without proof","CAN details not matching Aadhaar","Ignoring a returned application"],["Revenue Department income certificate"]),
]
BY_ID={s["id"]:s for s in SERVICES}

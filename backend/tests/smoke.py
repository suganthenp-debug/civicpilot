import json,uuid,urllib.request as u
B="http://127.0.0.1:8000/api"
def call(m,p,body=None,raw=None,head=None):
    req=u.Request(B+p,raw or (json.dumps(body).encode() if body is not None else None),head or {"Content-Type":"application/json"},method=m)
    try: r=u.urlopen(req)
    except u.HTTPError as e: r=e
    return r.status,json.loads(r.read())
def up(name,data):
    b=uuid.uuid4().hex
    raw=f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n\r\n'.encode()+data+f"\r\n--{b}--\r\n".encode()
    return call("POST","/documents",raw=raw,head={"Content-Type":"multipart/form-data; boundary="+b})
def ok(label,cond): print("PASS" if cond else "FAIL",label); assert cond
ok("health",call("GET","/health")[1]["status"]=="ok")
ok("5 services",len(call("GET","/services")[1])==5)
ok("service / 404",call("GET","/services/voter")[0]==200 and call("GET","/services/x")[0]==404)
r=call("POST","/agent/chat",{"message":"I want to apply for a student scholarship. What documents do I need?"})[1]
ok("chat scholarship",r["service"]["id"]=="scholarship" and len(r["trace"])==8 and "Income certificate" in r["checklist"] and r["source"]["url"].endswith("gov.in") and len(r["matches"])==2)
for m,i in [("fresh passport","passport"),("learner licence","licence"),("new voter id","voter"),("I need an income certificate","income")]:
    ok("intent "+i,call("POST","/agent/chat",{"message":m})[1]["service"]["id"]==i)
ok("unknown intent",not call("POST","/agent/chat",{"message":"hello"})[1].get("service"))
good={"citizen":True,"student":True,"tn":True,"income":100000,"marks":80}
e=lambda a:call("POST","/eligibility/check",{"service_id":"scholarship","answers":a})[1]["result"]
ok("eligibility 3 outcomes",e(good)=="Eligible" and e({})=="Likely Eligible" and e({**good,"income":900000})=="Not Eligible")
s,c=call("POST","/cases",{"service_id":"passport"}); p=f"/cases/{c['id']}"
ok("case create/get/list",s==201 and call("GET",p)[0]==200 and any(x["id"]==c["id"] for x in call("GET","/cases")[1]))
ok("case update",call("PATCH",p,{"status":"In Progress","steps_done":[0]})[1]["steps_done"]==[0] and call("PATCH",p,{"status":"Bad"})[0]==422)
call("PATCH",p+"/checklist",{"items":{"Aadhaar card":"have"}})
ok("checklist saved",call("GET",p)[1]["progress"]==33 and call("PATCH",p+"/checklist",{"items":{"x":"have"}})[0]==422)
ok("reminders",any(x["case_id"]==c["id"] for x in call("GET","/reminders")[1]))
ok("case delete",call("DELETE",p)[0]==200 and call("GET",p)[0]==404)
s,d=up("a.pdf",b"%PDF-1.4 test")
ok("upload/list/delete",s==201 and any(x["id"]==d["id"] for x in call("GET","/documents")[1]) and call("DELETE",f"/documents/{d['id']}")[0]==200)
ok("upload rejects",up("a.txt",b"x")[0]==400 and up("a.pdf",b"x")[0]==400 and up("a.pdf",b"%PDF"+b"0"*(10*1024*1024))[0]==413)

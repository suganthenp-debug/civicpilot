import os,json,sqlite3,uuid,datetime as dt
from contextlib import contextmanager
from typing import Literal
from fastapi import FastAPI,HTTPException,UploadFile,File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from data import SERVICES,BY_ID
from agent import run_agent,check,questions

BASE=os.path.dirname(os.path.abspath(__file__))
DB=os.getenv("CIVIC_DB",os.path.join(BASE,"civicpilot.db")); UP=os.path.join(BASE,"uploads"); os.makedirs(UP,exist_ok=True); os.makedirs(os.path.dirname(os.path.abspath(DB)),exist_ok=True)
STATUS=("Not Started","In Progress","Documents Ready","Applied","Completed")
@contextmanager
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    try:
        with c: yield c
    finally: c.close()
now=lambda: dt.datetime.now().isoformat(timespec="seconds")
def add_case(c,sid,title,status="Not Started",have=(),done=()):
    ck={d:("have" if i in have else "need") for i,d in enumerate(BY_ID[sid]["required_documents"])}
    return c.execute("insert into cases(service_id,title,status,checklist,steps_done,created) values(?,?,?,?,?,?)",(sid,title,status,json.dumps(ck),json.dumps(list(done)),now())).lastrowid
with db() as c:
    fresh=not c.execute("select 1 from sqlite_master where name='cases'").fetchone()
    c.execute("create table if not exists cases(id integer primary key,service_id,title,status,checklist,steps_done,created)")
    c.execute("create table if not exists docs(id integer primary key,name,stored,size,created)")
    if fresh:
        add_case(c,"scholarship","Demo: college scholarship","In Progress",(0,1,2),(0,)); add_case(c,"voter","Demo: first voter ID")

app=FastAPI(title="CivicPilot API")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
Answers=dict[str,bool|float|str|None]
class Chat(BaseModel): message:str=Field(min_length=1,max_length=1000); answers:Answers={}; service_id:str|None=None
class Elig(BaseModel): service_id:str; answers:Answers
class NewCase(BaseModel): service_id:str; title:str|None=Field(None,max_length=120)
class Patch(BaseModel): status:Literal[STATUS]|None=None; title:str|None=Field(None,min_length=1,max_length=120); steps_done:list[int]|None=None
class Checklist(BaseModel): items:dict[str,Literal["have","need"]]

def svc(i):
    if i not in BY_ID: raise HTTPException(404,"Service not found")
    return {**BY_ID[i],"questions":questions(i)}
def view(r):
    s=BY_ID[r["service_id"]]; ck=json.loads(r["checklist"]); done=json.loads(r["steps_done"])
    return {**dict(r),"checklist":ck,"steps_done":done,"service_name":s["name"],"progress":round(100*sum(v=="have" for v in ck.values())/len(ck)),
      "pending_steps":[x for i,x in enumerate(s["steps"]) if i not in done]}
def get_row(c,i):
    r=c.execute("select * from cases where id=?",(i,)).fetchone()
    if not r: raise HTTPException(404,"Case not found")
    return r

@app.get("/api/health")
def health(): return {"status":"ok"}
@app.get("/api/services")
def services(): return [svc(s["id"]) for s in SERVICES]
@app.get("/api/services/{sid}")
def service(sid:str): return svc(sid)
@app.post("/api/agent/chat")
def chat(b:Chat):
    if b.service_id: svc(b.service_id)
    return run_agent(b.message,b.answers,b.service_id)
@app.post("/api/eligibility/check")
def eligibility(b:Elig): svc(b.service_id); return check(b.service_id,b.answers)
@app.get("/api/cases")
def cases():
    with db() as c: return [view(r) for r in c.execute("select * from cases order by id desc")]
@app.post("/api/cases",status_code=201)
def create(b:NewCase):
    s=svc(b.service_id)
    with db() as c: return view(get_row(c,add_case(c,b.service_id,b.title or s["name"])))
@app.get("/api/cases/{i}")
def one(i:int):
    with db() as c: return view(get_row(c,i))
@app.patch("/api/cases/{i}")
def patch(i:int,b:Patch):
    with db() as c:
        r=get_row(c,i); d=b.model_dump(exclude_none=True)
        if "steps_done" in d:
            n=len(BY_ID[r["service_id"]]["steps"]); d["steps_done"]=json.dumps(sorted({x for x in d["steps_done"] if 0<=x<n}))
        for k,v in d.items(): c.execute(f"update cases set {k}=? where id=?",(v,i))
        return view(get_row(c,i))
@app.patch("/api/cases/{i}/checklist")
def checklist(i:int,b:Checklist):
    with db() as c:
        ck=json.loads(get_row(c,i)["checklist"])
        if set(b.items)-set(ck): raise HTTPException(422,"Unknown document in checklist")
        c.execute("update cases set checklist=? where id=?",(json.dumps({**ck,**b.items}),i))
        return view(get_row(c,i))
@app.delete("/api/cases/{i}")
def delete(i:int):
    with db() as c: get_row(c,i); c.execute("delete from cases where id=?",(i,))
    return {"deleted":i}
@app.post("/api/documents",status_code=201)
def upload(file:UploadFile=File(...)):
    name=os.path.basename(file.filename or ""); ext=os.path.splitext(name)[1].lower()
    magic={".pdf":b"%PDF",".png":b"\x89PNG",".jpg":b"\xff\xd8\xff",".jpeg":b"\xff\xd8\xff"}
    if ext not in magic: raise HTTPException(400,"Only PDF, JPG or PNG files are allowed")
    data=file.file.read(10*1024*1024+1)
    if len(data)>10*1024*1024: raise HTTPException(413,"File is larger than 10MB")
    if not data.startswith(magic[ext]): raise HTTPException(400,"File content does not match its type")
    stored=uuid.uuid4().hex+ext
    with open(os.path.join(UP,stored),"wb") as f: f.write(data)
    with db() as c:
        i=c.execute("insert into docs(name,stored,size,created) values(?,?,?,?)",(name,stored,len(data),now())).lastrowid
    return {"id":i,"name":name,"size":len(data)}
@app.get("/api/documents")
def documents():
    with db() as c: return [dict(r) for r in c.execute("select id,name,size,created from docs order by id desc")]
@app.delete("/api/documents/{i}")
def del_doc(i:int):
    with db() as c:
        r=c.execute("select stored from docs where id=?",(i,)).fetchone()
        if not r: raise HTTPException(404,"Document not found")
        c.execute("delete from docs where id=?",(i,))
    p=os.path.join(UP,r["stored"])
    if os.path.exists(p): os.remove(p)
    return {"deleted":i}
@app.get("/api/reminders")
def reminders():
    out=[]
    for k in cases():
        if k["status"] in("Applied","Completed"):
            if k["status"]=="Applied": out.append(dict(case_id=k["id"],title=k["title"],text="Track application status on the official portal",due="This week"))
            continue
        age=(dt.datetime.now()-dt.datetime.fromisoformat(k["created"])).days
        due="Overdue" if age>14 else "This week"
        need=[d for d,v in k["checklist"].items() if v=="need"]
        if need: out.append(dict(case_id=k["id"],title=k["title"],text=f"Collect {len(need)} document(s): {', '.join(need[:3])}",due=due))
        if k["pending_steps"]: out.append(dict(case_id=k["id"],title=k["title"],text="Next step: "+k["pending_steps"][0],due="Next" if need else due))
    return out

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT") or 8000))

import os,re,json,urllib.request
from typing import TypedDict
from langgraph.graph import StateGraph,END
from data import BY_ID,SERVICES,Q

def check(sid,answers):
    reasons=[];fail=soft=False
    for r in BY_ID[sid]["rules"]:
        a=answers.get(r["field"])
        if a is None or a=="": ok=None
        else:
            try:
                ok = float(a)>=r["value"] if r["op"]=="ge" else float(a)<=r["value"] if r["op"]=="le" else (str(a).lower() in("true","yes","1"))==r["value"]
            except (ValueError,TypeError): ok=None
        reasons.append(dict(rule=r["text"],status="unanswered" if ok is None else "passed" if ok else "failed" if r["hard"] else "warning"))
        fail|=ok is False and r["hard"]; soft|=ok is None or (ok is False and not r["hard"])
    return dict(result="Not Eligible" if fail else "Likely Eligible" if soft else "Eligible",reasons=reasons)

def questions(sid):
    return [dict(field=f,label=Q[f][0],type=Q[f][1]) for f in dict.fromkeys(r["field"] for r in BY_ID[sid]["rules"])]

def extract(t):
    a={}
    if m:=re.search(r"(?:i am|i'm|age)\s*(\d{1,2})\b",t): a["age"]=int(m[1])
    if "student" in t or "college" in t: a["student"]=True
    if "tamil nadu" in t or "chennai" in t: a["tn"]=True
    return a

def env_key(n):
    if os.getenv(n): return os.getenv(n)
    p=os.path.join(os.path.dirname(__file__),"..",".env")
    if os.path.exists(p):
        for l in open(p,encoding="utf-8",errors="ignore"):
            if l.startswith(n+"="): return l.split("=",1)[1].strip()

def reword(text):
    prompt="Rewrite in plain friendly English. Add no facts, never claim anything was submitted: "+text
    def post(url,body,head):
        req=urllib.request.Request(url,json.dumps(body).encode(),{"Content-Type":"application/json",**head})
        return json.load(urllib.request.urlopen(req,timeout=30))
    try:
        if k:=env_key("OPENAI_API_KEY"):
            return post("https://api.openai.com/v1/chat/completions",{"model":"gpt-4o-mini","messages":[{"role":"user","content":prompt}]},{"Authorization":"Bearer "+k})["choices"][0]["message"]["content"],"openai"
        if k:=env_key("GEMINI_API_KEY"):
            return post("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent",{"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"thinkingConfig":{"thinkingLevel":"MINIMAL"}}},{"x-goog-api-key":k})["candidates"][0]["content"]["parts"][0]["text"],"gemini" 
    except Exception as e: print("REWORD ERROR:",e,flush=True)
    return text,"demo"

class St(TypedDict):
    message:str; answers:dict; service_id:str; out:dict; trace:list

def node(name,fn):
    def run(s):
        out=dict(s["out"]); extra={}
        sv=BY_ID.get(s["service_id"])
        detail=fn(s,sv,out,extra)
        return {**extra,"out":out,"trace":s["trace"]+[dict(node=name,detail=detail)]}
    return run

def intent(s,sv,o,x):
    t=s["message"].lower()
    score={v["id"]:sum(len(k) for k in v["keywords"] if re.search(r"\b"+re.escape(k)+r"\b",t)) for v in SERVICES}
    best=max(score,key=score.get)
    x["service_id"]=best if score[best] else (s["service_id"] or "")
    x["answers"]={**extract(t),**s["answers"]}
    return "Detected: "+BY_ID[x["service_id"]]["name"] if x["service_id"] else "No supported service detected"
def plan(s,sv,o,x): o["service"]=sv; return "Plan: verify source, eligibility, documents, steps" if sv else "Ask the user to choose a service"
def search(s,sv,o,x):
    if not sv: return "Skipped"
    o["matches"]=sv["schemes"]; o["source"]=dict(name=sv["source_name"],url=sv["source_url"],note="Curated data. Verify fees, dates and rules on the official site.")
    return "Curated source: "+sv["source_name"]
def elig(s,sv,o,x):
    if not sv: return "Skipped"
    o["eligibility"]=check(sv["id"],s["answers"]); o["questions"]=questions(sv["id"]); o["answers"]=s["answers"]; return o["eligibility"]["result"]
def docs(s,sv,o,x):
    if not sv: return "Skipped"
    o["checklist"]=sv["required_documents"]; o["optional"]=sv["optional_documents"]; return f"{len(o['checklist'])} required documents"
def memory(s,sv,o,x): return "Ready to save as a case in My Cases" if sv else "Nothing to save"
def progress(s,sv,o,x):
    if not sv: return "Skipped"
    o["next_steps"]=sv["steps"]; return f"{len(sv['steps'])} steps pending"
def final(s,sv,o,x):
    if not sv:
        o["reply"]="I can guide you with: "+", ".join(v["name"] for v in SERVICES)+". Which one do you need?"; o["mode"]="demo"; return "Asked for clarification"
    o["reply"],o["mode"]=reword(f"This looks like {sv['name']}. You need {len(sv['required_documents'])} required documents. Current eligibility: {o['eligibility']['result']}. Answer the eligibility questions, then follow the steps. You apply yourself on the official site; CivicPilot only guides you.")
    return "Guidance ready"

NODES=[("Intent Understanding",intent),("Planning",plan),("Official Information Search",search),("Eligibility Checking",elig),("Document Analysis",docs),("Application Memory",memory),("Progress Tracking",progress),("Final Guidance",final)]
g=StateGraph(St)
for n,f in NODES: g.add_node(n,node(n,f))
g.set_entry_point(NODES[0][0])
for (a,_),(b,_) in zip(NODES,NODES[1:]): g.add_edge(a,b)
g.add_edge(NODES[-1][0],END)
graph=g.compile()

def run_agent(message,answers,service_id):
    r=graph.invoke(dict(message=message,answers=answers,service_id=service_id or "",out={},trace=[]))
    return {**r["out"],"trace":r["trace"]}

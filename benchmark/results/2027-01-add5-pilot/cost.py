import statistics as st, subprocess, json, glob, re
# tokens, tool calls, seconds, as each Agent result reported them
s1={1:(104710,10,200.65),2:(91815,12,183.018),3:(93923,7,151.054),4:(94678,7,166.287),5:(93485,7,162.689),6:(108640,20,240.042),7:(110901,10,215.074),8:(89533,7,125.49),9:(122415,12,373.345),10:(95617,8,165.127)}
s2={3:(98527,7,161.593),4:(119481,12,202.676),7:(128513,11,235.741),8:(103584,9,175.579)}
arm={w.split()[0]:(w.split()[1],w.split()[2]) for w in open("/tmp/m5/map.txt")}
def agg(a,task):
    rows=[]
    for w,(x,t) in arm.items():
        if x==a and t==task:
            i=int(w[2:]); r=s1[i]
            if task=="wm": r=tuple(p+q for p,q in zip(r,s2[i]))
            rows.append(r)
    return rows
tot={}
for a in ("41","5"):
    for task in ("amb","wm"):
        rows=agg(a,task)
        print(a,task,len(rows),"mean tok %d tools %.1f sec %d"%tuple(st.mean(c) for c in zip(*rows)),"| median tok %d sec %d"%(st.median(r[0] for r in rows),st.median(r[2] for r in rows)))
        tot.setdefault(a,[]).extend(rows)
r=[sum(c) for c in zip(*tot["5"])]; q=[sum(c) for c in zip(*tot["41"])]
print("totals 41",q,"5",r,"ratio",[round(x/y,3) for x,y in zip(r,q)])
def git(w,*a): return subprocess.run(["git","-C",f"/tmp/m5/ws/{w}",*a],capture_output=True,text=True).stdout
for w,(a,t) in arm.items():
    log=git(w,"log","--reverse","--format=%s").splitlines()
    tasks=glob.glob(f"/tmp/m5/ws/{w}/.add/tasks/*.md")
    txt="".join(open(f).read() for f in tasks)
    fz=next((i for i,s in enumerate(log) if s.startswith("freeze(")),None); 
    first_app=next((i for i,h in enumerate(git(w,"log","--reverse","--format=%H").split()) if any(p.startswith("app/") and p.endswith(".py") for p in git(w,"show","--name-only","--format=",h).split())),None)
    verdicts=re.findall(r"verify\([^)]*\): ([A-Z-]+)","\n".join(log))
    lines=lambda pat: sum(len(open(f,errors="ignore").read().splitlines()) for f in glob.glob(f"/tmp/m5/ws/{w}/{pat}",recursive=True))
    print(w,a,t,"freeze@",fz,"app@",first_app,verdicts,"seal-files",len(glob.glob(f"/tmp/m5/ws/{w}/.add/tasks/*.seal")),"trust",len(re.findall(r"(?m)^trust:",txt)),"threat",bool(re.search("(?i)threat",txt)),"add-lines",lines(".add/**/*.md"),"test-lines",lines("tests/**/*.py"),"app-lines",lines("app/**/*.py"))

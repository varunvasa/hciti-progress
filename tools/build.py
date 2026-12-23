"""Rebuild index.html from raw database dumps of the three Claude progress pages.
Usage: python3 tools/build.py DUMPDIR YYYY-MM-DD
DUMPDIR holds JSON files, each a list of {"id":..., "data":{...}} as db_list returns:
  am_prog am_pierlist am_ucomp am_umeta am_ureach am_config am_piers am_sched am_docs
  ky_acts ky_prog ky_config ky_ptarget ky_ucomp ky_umeta ky_ureach ky_sched ky_docs
  fs_prog fs_pierlist fs_config fs_piers fs_ucomp fs_umeta fs_ureach fs_docs   (all .json)
Missing files are treated as empty. Remarks, issues, hindrances, names and daily logs are never published;
only drawing-type document links (GAD, designs, drawings, programme) are. The build refuses to write
index.html if a banned word or any remark/name text from the dumps would appear in it."""
import json,sys,os,re,math
def jr(x,n=0):
    v=math.floor(x*10**n+0.5)/10**n
    return int(v) if n==0 else v
D=sys.argv[1];UPD=sys.argv[2]
def L(n):
    p=os.path.join(D,n)
    if not os.path.exists(p):return[]
    x=json.load(open(p));return x if isinstance(x,list) else x.get('docs',[])
def progmap(rows):
    m={}
    for r in rows:
        v=r.get('data',r)
        if v.get('pier'):m.setdefault(v['pier'],{})[v['act']]=v.get('p',0) or 0
    return m
def cfgof(rows,dflt):
    for r in rows:
        if r.get('id')=='scope':dflt.update({k:v for k,v in r['data'].items() if k in dflt});
    return dflt
def pv(d,p,a):return d.get(p,{}).get(a,0)
def prog(d,p,acts):return sum(w*pv(d,p,a)/100 for a,w in acts)
def gp(d,p,acts,g):
    sub=acts[g[1]:g[2]];W=sum(w for a,w in sub);return jr(sum(w*pv(d,p,a)/100 for a,w in sub)/W*100,1)
def cur(d,p,acts,names):
    for a,w in acts:
        if pv(d,p,a)<100:return names[a]
    return "Complete"
def stages(d,P,acts,G,n):
    out=[]
    for g in G:
        sub=acts[g[1]:g[2]];W=sum(w for a,w in sub)
        out.append(dict(n=g[0],pc=jr(sum(w*pv(d,p,a)/100 for p in P for a,w in sub)/n/W*100,1),st=sum(1 for p in P if gp(d,p,acts,g)>0),cm=sum(1 for p in P if gp(d,p,acts,g)>=100)))
    return out
def pnum(x):return int(re.sub(r'\D','',x) or 0)
# ---- Allwyn–Miyapur
AM_ACTS=[("a1",2),("a2",2),("a3",8),("a4",2),("a5",2),("a6",6),("a7",3),("a7c",5),("a8",2),("a9",6),("a10",8),("a11",4),("a11b",4),("a12",3),("a13",3),("a14",8),("a15",8),("a16",3),("a17",6),("a18",6),("a19",4),("a20",2),("a21",3)]
AM_G=[("Foundation",0,9),("Substructure",9,15),("Superstructure",15,23)]
AM_N={"a1":"Survey & barricading","a2":"Utility clearance","a3":"Excavation","a4":"Founding strata check","a5":"PCC","a6":"Footing reinforcement","a7":"Footing shuttering","a7c":"Footing concrete","a8":"Curing & backfill","a9":"Pier stem reinforcement","a10":"Pier stem concrete","a11":"Pier cap casting","a11b":"Pier cap erection","a12":"Pedestals & bearings","a13":"Finishing","a14":"Girder casting","a15":"Girder erection","a16":"Cross girders","a17":"Deck slab reinforcement","a18":"Deck slab concrete","a19":"Crash barrier","a20":"Expansion joints","a21":"Wearing coat"}
amc=cfgof(L('am_config.json'),dict(piers=46,ramps=2,rw=1))
amp=progmap(L('am_prog.json'))
AP=sorted(set(["P28","P29","P30","P31","P32"]+[r['data'].get('name') or r['id'] for r in L('am_pierlist.json')]),key=pnum)
am_over=jr(sum(prog(amp,p,AM_ACTS) for p in AP)/(amc['piers']+amc['rw']*amc['ramps']),1)
uc={r['id']:r['data'] for r in L('am_ucomp.json')};um={r['id']:r['data'] for r in L('am_umeta.json')};ur={r['id']:r['data'] for r in L('am_ureach.json')}
RDEF={"r1":(990,1590),"r2":(1590,2190),"r3":(2190,2780)}
def rlen(r):x=ur.get('duct_'+r,{});s=x.get('start',RDEF[r][0]);e=x.get('end',RDEF[r][1]);return max(0,e-s)
DC=["ex","pcc","rs","rc","ws","wc","ss","sc","rk","cl","cm"];WC=["pp","tr","pl","jt","ti","dc"]
def rp(prefix,length,comps,nos=()):
    s=0;n=0
    for c in comps:
        if length>0:s+=min(1,(uc.get(prefix+c,{}).get('done',0) or 0)/length);n+=1
    for c in nos:
        t=float(uc.get(prefix+c,{}).get('total',0) or 0)
        if t>0:s+=min(1,(uc.get(prefix+c,{}).get('done',0) or 0)/t);n+=1
    return jr(s/n*100,1) if n else 0
dl={r:rlen(r) for r in RDEF};duct=sum(rp('duct_%s_'%r,dl[r],DC,("dt",))*dl[r] for r in RDEF)/max(1,sum(dl.values()))
wl={k:rp(k+'_',um.get(k,{}).get('len',0) or 0,WC) for k in["wtl","w300","w150"]}
am=dict(over=am_over,stage=stages(amp,AP,AM_ACTS,AM_G,amc['piers']),tracked=len(AP),total=amc['piers'],
 piers=[dict(id=p,pc=jr(prog(amp,p,AM_ACTS),1),stage=cur(amp,p,AM_ACTS,AM_N),g=[gp(amp,p,AM_ACTS,g) for g in AM_G]) for p in AP],
 util=[dict(n="Electrical utility duct (3 reaches, %.2f km)"%(sum(dl.values())/1000),pc=jr(duct,1)),dict(n="1500 mm dia water transmission line",pc=jr(wl['wtl'],1)),dict(n="300 mm dia water line",pc=jr(wl['w300'],1)),dict(n="150 mm dia water line",pc=jr(wl['w150'],1))])
# ---- Fox Sagar
FS_ACTS=[("a1",2),("a2",2),("a3",10),("a4",8),("a5",2),("a6",2),("a7",6),("a8",5),("a9",7),("a10",7),("a11",3),("a12",2),("a14",10),("a15",8),("a16",4),("a17",6),("a18",6),("a19",4),("a20",3),("a21",3)]
FS_G=[("Foundation",0,7),("Substructure",7,12),("Superstructure",12,20)]
FS_N={"a1":"Survey & barricading","a2":"Utility clearance","a3":"Pile boring","a4":"Pile concrete","a5":"Pile testing","a6":"Pile cap excavation & PCC","a7":"Pile cap concrete","a8":"Pier / portal leg reinforcement","a9":"Pier / portal leg concrete","a10":"Pier cap / portal beam","a11":"Pedestals & bearings","a12":"Finishing","a14":"Steel girder fabrication","a15":"Girder erection","a16":"Cross girders & bracings","a17":"Deck slab reinforcement","a18":"Deck slab concrete","a19":"Crash barrier","a20":"Expansion joints","a21":"Wearing coat"}
AB_ACTS=[("b1",3),("b2",5),("b3",10),("b4",4),("b5",10),("b6",12),("b7",10),("b8",14),("b9",12),("b10",6),("b11",8),("b12",6)]
RA_ACTS=[("q1",15),("q2",35),("q3",20),("q4",10),("q5",10),("q6",10)]
fsc=cfgof(L('fs_config.json'),dict(piers=6,ramps=2,rw=1))
fp={}
F7=["a1","a2","a3","a4","a5","a6","a7"]
for p in["P1","P2","P5","P6"]:fp[p]={a:100 for a in F7}
for p in["P3","P4"]:fp[p]={"a1":100,"a2":100,"a3":50,"a4":50,"a5":50,"a6":50,"a7":50}
for a in["a8","a9","a10"]:fp["P6"][a]=100
for p,v in progmap(L('fs_prog.json')).items():fp.setdefault(p,{}).update(v)
FP=sorted(set(["P1","P2","P3","P4","P5","P6"]+[r['data'].get('name') or r['id'] for r in L('fs_pierlist.json')]),key=pnum)
FSPROG=fp
abp=lambda p:prog(fp,p,AB_ACTS);rap=lambda p:prog(fp,p,RA_ACTS)
fs_over=jr((sum(prog(fp,p,FS_ACTS) for p in FP)+abp("A1")+abp("A2")+fsc['rw']*(rap("R1")+rap("R2")))/(fsc['piers']+2+fsc['rw']*fsc['ramps']),1)
def abtile(p):pc=jr(abp(p),1);return dict(id=p+" (abutment)",pc=pc,stage="Complete" if pc>=100 else ("In progress" if pc>0 else "Not started"),g=[pc,0,0])
fs=dict(over=fs_over,stage=stages(fp,FP,FS_ACTS,FS_G,fsc['piers']),
 piers=[abtile("A1")]+[dict(id=p+(" (portal)" if p in("P3","P4") else ""),pc=jr(prog(fp,p,FS_ACTS),1),stage=cur(fp,p,FS_ACTS,FS_N),g=[gp(fp,p,FS_ACTS,g) for g in FS_G]) for p in FP]+[abtile("A2")])
# ---- Kukatpally Y Jn / IDL — same method as the page: overall = ew% enabling works + (100-ew)% flyover piers
def clean(s):
    s=re.sub(r"\(Traffic Police\)|\(DCP[^)]*\)","",s)
    s=re.sub(r"\bEx-[A-Z]+ property","affected property",s)
    s=re.sub(r"\b[A-Z][a-z]+ [A-Z][a-z]+ property\b","affected property",s)
    return re.sub(r"\s+"," ",s).strip()
GFIX={("yjn","B"):"Affected property B – demolition, utilities & service road",("yjn","C"):"Affected property C (29L) – demolition, utilities & service road"}
def num(x):
    try:
        v=float(x);return v if math.isfinite(v) else 0
    except:return 0
R=[r['data'] for r in L('ky_acts.json')]
kp={r['id']:num(r['data'].get('p')) for r in L('ky_prog.json')}
kc={'ew':15,'rw':1}
for r in L('ky_config.json'):
    if r.get('id')=='scope':
        v=r['data'];kc={'ew':15 if v.get('ew') is None else num(v['ew']),'rw':1 if v.get('rw') is None else num(v['rw'])}
KSTR={"idl":dict(n="IDL Lake Jn flyover",units=["IA1","IP1","IP2","IP3","IP4","IP5","IP6","IP7","IA2"],ramps=["IR1","IR2"]),
      "yjn":dict(n="Kukatpally 'Y' Jn flyover",units=["YA1","YP1","YP2","YP3","YP4","YP5","YP6","YA2"],ramps=["YR1","YR2"])}
KACTS=[("a1",2),("a2",2),("a3",8),("a4",2),("a5",2),("a6",6),("a7",8),("a8",2),("a9",6),("a10",8),("a11",8),("a12",3),("a13",3),("a14",8),("a15",8),("a16",3),("a17",6),("a18",6),("a19",4),("a20",2),("a21",3)]
KRACTS=[("q1",20),("q2",50),("q3",10),("q4",10),("q5",10)]
def kA(s,u):
    if u[1]=="R":return KRACTS
    return KACTS[:13] if KSTR[s]['units'][-1]==u else KACTS
def kup(s,u):
    A=kA(s,u);w=sum(x for _,x in A);return jr(sum(x*kp.get(u+"_"+a,0)/100 for a,x in A)/w*100,1) if w else 0
def fly(s):
    us=KSTR[s]['units'];rs=KSTR[s]['ramps'];n=len(us)+kc['rw']*len(rs)
    return jr((sum(kup(s,u) for u in us)+sum(kc['rw']*kup(s,u) for u in rs))/n,1) if n else 0
def pct(a):
    if a.get('st')=="Completed":return 100
    if num(a.get('total'))>0:return max(0,min(100,jr(num(a.get('done'))/num(a['total'])*100)))
    return max(0,min(100,jr(num(a.get('pct')))))
def enp(s):
    it=[a for a in R if a.get('s')==s and a.get('k')!='g'];return jr(sum(pct(a) for a in it)/len(it),1) if it else 0
def ulab(s,u):
    if u[1]=="R":return "Approach A1" if u[2]=="1" else "Approach A2"
    return ("K" if s=="yjn" else "")+u[1:]
ky=[]
for s in KSTR:
    groups=[]
    for g in sorted([r for r in R if r.get('s')==s and r.get('k')=='g'],key=lambda r:num(r.get('ord'))):
        acts=sorted([r for r in R if r.get('s')==s and r.get('g')==g['g'] and r.get('k')!='g'],key=lambda r:num(r.get('ord')))
        groups.append(dict(no=g.get('no',''),n=GFIX.get((s,g['g']),clean(g['name'])),tgt=g.get('tgt',''),pc=jr(sum(pct(r) for r in acts)/len(acts)) if acts else 0,
          acts=[dict(no=r.get('no',''),n=clean(r.get('name','')),k=r.get('k'),pc=pct(r),st=('Completed' if pct(r)>=100 else r.get('st','')),pf=r.get('pf','')) for r in acts]))
    en=enp(s);fp=fly(s);e=kc['ew']/100
    units=KSTR[s]['units']+KSTR[s]['ramps']
    groups.append(dict(no='',n="Flyover construction (foundations to deck, approaches)",tgt='',pc=fp,
      acts=[dict(no='',n=ulab(s,u),k='a',pc=kup(s,u),st=('Completed' if kup(s,u)>=100 else ('In progress' if kup(s,u)>0 else 'Not started')),pf='') for u in units]))
    ky.append(dict(id=s,n=KSTR[s]['n']+" · enabling works %s%%, flyover %s%%"%(en,fp),pc=jr(e*en+(1-e)*fp,1),groups=groups))
# ---- raw, sanitised inputs for the detailed (read-only) views. No remarks, names, "by" fields or free text.
BANNED=re.compile(r"\bMLA\b|Reddy",re.I)
SAFE=re.compile(r"^[A-Za-z0-9 .,&()+/'\u2013-]{1,60}$")
def safe_txt(x,dflt=""):
    x=str(x or "").strip()
    return x if x and SAFE.match(x) and not BANNED.search(x) else dflt
def rawprog(m):return {p:{a:{"p":num(v)} for a,v in acts.items()} for p,acts in m.items()}
def holds(rows):
    h={}
    for r in rows:
        v=r.get('data',r)
        if v.get('pier') and v.get('h'):h.setdefault(v['pier'],[]).append(v['act'])
    return h
def targets(rows,key='target'):
    o={}
    for r in rows:
        t=r['data'].get(key) or ''
        if re.match(r"^\d{4}-\d{2}-\d{2}$",t):o[r['id']]=t
    return o
def ucraw(rows):return {r['id']:{"done":num(r['data'].get('done')),"total":num(r['data'].get('total'))} for r in rows}
def umraw(rows):return {r['id']:{"len":num(r['data'].get('len')),"plan":r['data'].get('plan') if re.match(r"^\d{4}-\d{2}-\d{2}$",str(r['data'].get('plan') or '')) else "","block":bool(r['data'].get('block'))} for r in rows}
def urraw(rows):return {r['id']:{"name":safe_txt(r['data'].get('name')),"start":num(r['data'].get('start')),"end":num(r['data'].get('end'))} for r in rows}
DATE=re.compile(r"^\d{4}-\d{2}-\d{2}$")
def schraw(rows):
    o={"done":{},"dates":{}}
    for r in rows:
        v=r['data']
        if v.get('done'):o['done'][r['id']]=True
        s=v.get('s') if DATE.match(str(v.get('s') or '')) else '';e=v.get('e') if DATE.match(str(v.get('e') or '')) else ''
        if s or e:o['dates'][r['id']]={"s":s,"e":e}
    return o
PUBDOC={"GAD","Structural design","Drawings","Programme & PERT"}
def docsraw(rows):
    out=[]
    for r in rows:
        v=r['data'];u=str(v.get('url') or '')
        if v.get('cat') not in PUBDOC or not re.match(r"^https://(drive|docs)\.google\.com/",u):continue
        nm=str(v.get('name') or '').strip()
        if not nm or BANNED.search(nm):continue
        out.append(dict(name=nm[:120],cat=v['cat'],date=v.get('date','') if DATE.match(str(v.get('date') or '')) else '',url=u))
    return sorted(out,key=lambda d:(d['cat'],d['name']))
amcfg=cfgof(L('am_config.json'),dict(piers=46,ramps=2,rw=1,ups=0,uw=5))
am['raw']=dict(cfg=amcfg,piers=AP,prog=rawprog(amp),hold=holds(L('am_prog.json')),targets=targets(L('am_piers.json')),
  uc=ucraw(L('am_ucomp.json')),um=umraw(L('am_umeta.json')),rch=urraw(L('am_ureach.json')),sched=schraw(L('am_sched.json')),docs=docsraw(L('am_docs.json')))
fscfg=cfgof(L('fs_config.json'),dict(piers=6,ramps=2,rw=1,ups=0,uw=5))
fs['raw']=dict(cfg=fscfg,piers=FP,prog=rawprog(FSPROG),hold=holds(L('fs_prog.json')),targets=targets(L('fs_piers.json')),
  uc=ucraw(L('fs_ucomp.json')),um=umraw(L('fs_umeta.json')),rch=urraw(L('fs_ureach.json')),docs=docsraw(L('fs_docs.json')))
KEEP=("s","k","g","no","ord","st","pct","done","total","unit","ps","pf","as","af","tgt")
kacts=[]
for r in L('ky_acts.json'):
    v=r['data']
    if v.get('s') not in ("idl","yjn"):continue
    a={k:v[k] for k in KEEP if k in v and v[k] not in (None,"")}
    for k in ("ps","pf","as","af","tgt"):
        if k in a and not DATE.match(str(a[k])):del a[k]
    for k in ("pct","done","total","ord"):
        if k in a:a[k]=num(a[k])
    if a.get('unit') and not SAFE.match(str(a['unit'])):del a['unit']
    a['name']=GFIX.get((v.get('s'),v.get('g')),clean(v.get('name',''))) if v.get('k')=='g' else clean(v.get('name',''))
    if BANNED.search(a['name']):a['name']="Activity "+str(v.get('no',''))
    kacts.append(a)
kprog={}
for r in L('ky_prog.json'):
    kprog[r['id']]={"p":num(r['data'].get('p'))}
    if r['data'].get('h'):kprog[r['id']]["h"]=True
KYRAW=dict(cfg=kc,acts=kacts,prog=kprog,targets=targets(L('ky_ptarget.json')),uc=ucraw(L('ky_ucomp.json')),um=umraw(L('ky_umeta.json')),
  rch=urraw(L('ky_ureach.json')),sched=schraw(L('ky_sched.json')),docs=docsraw(L('ky_docs.json')))
DATA=dict(updated=UPD,am=am,fs=fs,ky=ky,kyraw=KYRAW)
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl=open(os.path.join(root,'tools','template.html')).read()
OUT=tpl.replace('/*DATA*/null',json.dumps(DATA,ensure_ascii=False).replace("</","<\\/"))
# privacy self-check: no banned words, no remark / name / free-text value from the dumps may reach the page
bad=[m.group(0) for m in BANNED.finditer(OUT)]
FREE=("r","rem","by","ub","desc","issue","work","remark","agency","with","loc","piers","dep")
# public text (e.g. activity names, statuses) is masked out first, so a remark that merely
# coincides with part of a public name is not mistaken for a leaked remark
PUB=set()
for f in os.listdir(D):
    if not f.endswith('.json'):continue
    for r in L(f):
        v=r.get('data',r) if isinstance(r,dict) else {}
        if isinstance(v,dict):
            for k,s in v.items():
                if k not in FREE and isinstance(s,str) and len(s.strip())>=8:
                    PUB.add(s.strip());PUB.add(clean(s))
# remarks can only leak through the embedded data (the template's fixed text is not from the dumps)
MASK=json.dumps(DATA,ensure_ascii=False)
for p in sorted(PUB,key=len,reverse=True):
    MASK=MASK.replace(json.dumps(p,ensure_ascii=False)[1:-1],'')
for f in os.listdir(D):
    if not f.endswith('.json'):continue
    for r in L(f):
        v=r.get('data',r) if isinstance(r,dict) else {}
        for k in FREE:
            t=v.get(k) if isinstance(v,dict) else None
            t=t.strip() if isinstance(t,str) else ''
            if (len(t)>=12 or (len(t)>=8 and ' ' in t)) and t in MASK:bad.append(f+":"+k)
if bad:
    print("PRIVACY CHECK FAILED, index.html not written:",sorted(set(bad))[:20]);sys.exit(2)
open(os.path.join(root,'index.html'),'w').write(OUT)
print("built",UPD,"AM",am_over,"FS",fs_over,"KY",[k['pc'] for k in ky])

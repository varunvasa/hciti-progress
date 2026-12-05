"""Rebuild index.html from raw database dumps of the three Claude progress pages.
Usage: python3 tools/build.py DUMPDIR YYYY-MM-DD
DUMPDIR holds JSON files, each a list of {"id":..., "data":{...}} as db_list returns:
  am_prog.json am_pierlist.json am_ucomp.json am_umeta.json am_ureach.json am_config.json
  ky_acts.json   fs_prog.json fs_pierlist.json fs_config.json
Missing files are treated as empty. Remarks, issues, names and documents are never published."""
import json,sys,os,re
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
    sub=acts[g[1]:g[2]];W=sum(w for a,w in sub);return round(sum(w*pv(d,p,a)/100 for a,w in sub)/W*100,1)
def cur(d,p,acts,names):
    for a,w in acts:
        if pv(d,p,a)<100:return names[a]
    return "Complete"
def stages(d,P,acts,G,n):
    out=[]
    for g in G:
        sub=acts[g[1]:g[2]];W=sum(w for a,w in sub)
        out.append(dict(n=g[0],pc=round(sum(w*pv(d,p,a)/100 for p in P for a,w in sub)/n/W*100,1),st=sum(1 for p in P if gp(d,p,acts,g)>0),cm=sum(1 for p in P if gp(d,p,acts,g)>=100)))
    return out
def pnum(x):return int(re.sub(r'\D','',x) or 0)
# ---- Allwyn–Miyapur
AM_ACTS=[("a1",2),("a2",2),("a3",8),("a4",2),("a5",2),("a6",6),("a7",3),("a7c",5),("a8",2),("a9",6),("a10",8),("a11",4),("a11b",4),("a12",3),("a13",3),("a14",8),("a15",8),("a16",3),("a17",6),("a18",6),("a19",4),("a20",2),("a21",3)]
AM_G=[("Foundation",0,9),("Substructure",9,15),("Superstructure",15,23)]
AM_N={"a1":"Survey & barricading","a2":"Utility clearance","a3":"Excavation","a4":"Founding strata check","a5":"PCC","a6":"Footing reinforcement","a7":"Footing shuttering","a7c":"Footing concrete","a8":"Curing & backfill","a9":"Pier stem reinforcement","a10":"Pier stem concrete","a11":"Pier cap casting","a11b":"Pier cap erection","a12":"Pedestals & bearings","a13":"Finishing","a14":"Girder casting","a15":"Girder erection","a16":"Cross girders","a17":"Deck slab reinforcement","a18":"Deck slab concrete","a19":"Crash barrier","a20":"Expansion joints","a21":"Wearing coat"}
amc=cfgof(L('am_config.json'),dict(piers=46,ramps=2,rw=1))
amp=progmap(L('am_prog.json'))
AP=sorted(set(["P28","P29","P30","P31","P32"]+[r['data'].get('name') or r['id'] for r in L('am_pierlist.json')]),key=pnum)
am_over=round(sum(prog(amp,p,AM_ACTS) for p in AP)/(amc['piers']+amc['rw']*amc['ramps']),1)
uc={r['id']:r['data'] for r in L('am_ucomp.json')};um={r['id']:r['data'] for r in L('am_umeta.json')};ur={r['id']:r['data'] for r in L('am_ureach.json')}
RDEF={"r1":(990,1590),"r2":(1590,2190),"r3":(2190,2780)}
def rlen(r):x=ur.get('duct_'+r,{});s=x.get('start',RDEF[r][0]);e=x.get('end',RDEF[r][1]);return max(0,e-s)
DC=["ex","pcc","rs","rc","ws","wc","ss","sc","rk","cl","cm"];WC=["pp","tr","pl","jt","ti","dc"]
def rp(prefix,length,comps):
    if length<=0:return 0
    return sum(min(1,(uc.get(prefix+c,{}).get('done',0) or 0)/length) for c in comps)/len(comps)*100
dl={r:rlen(r) for r in RDEF};duct=sum(rp('duct_%s_'%r,dl[r],DC)*dl[r] for r in RDEF)/max(1,sum(dl.values()))
wl={k:rp(k+'_',um.get(k,{}).get('len',0) or 0,WC) for k in["wtl","w300","w150"]}
am=dict(over=am_over,stage=stages(amp,AP,AM_ACTS,AM_G,amc['piers']),tracked=len(AP),total=amc['piers'],
 piers=[dict(id=p,pc=round(prog(amp,p,AM_ACTS),1),stage=cur(amp,p,AM_ACTS,AM_N),g=[gp(amp,p,AM_ACTS,g) for g in AM_G]) for p in AP],
 util=[dict(n="Electrical utility duct (3 reaches, %.2f km)"%(sum(dl.values())/1000),pc=round(duct,1)),dict(n="1500 mm dia water transmission line",pc=round(wl['wtl'],1)),dict(n="300 mm dia water line",pc=round(wl['w300'],1)),dict(n="150 mm dia water line",pc=round(wl['w150'],1))])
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
abp=lambda p:prog(fp,p,AB_ACTS);rap=lambda p:prog(fp,p,RA_ACTS)
fs_over=round((sum(prog(fp,p,FS_ACTS) for p in FP)+abp("A1")+abp("A2")+fsc['rw']*(rap("R1")+rap("R2")))/(fsc['piers']+2+fsc['rw']*fsc['ramps']),1)
def abtile(p):pc=round(abp(p),1);return dict(id=p+" (abutment)",pc=pc,stage="Complete" if pc>=100 else ("In progress" if pc>0 else "Not started"),g=[pc,0,0])
fs=dict(over=fs_over,stage=stages(fp,FP,FS_ACTS,FS_G,fsc['piers']),
 piers=[abtile("A1")]+[dict(id=p+(" (portal)" if p in("P3","P4") else ""),pc=round(prog(fp,p,FS_ACTS),1),stage=cur(fp,p,FS_ACTS,FS_N),g=[gp(fp,p,FS_ACTS,g) for g in FS_G]) for p in FP]+[abtile("A2")])
# ---- Kukatpally Y Jn / IDL
def clean(s):
    s=re.sub(r"\(Traffic Police\)|\(DCP[^)]*\)","",s)
    s=re.sub(r"\bEx-[A-Z]+ property","affected property",s)
    s=re.sub(r"\b[A-Z][a-z]+ [A-Z][a-z]+ property\b","affected property",s)
    return re.sub(r"\s+"," ",s).strip()
GFIX={("yjn","B"):"Affected property B – demolition, utilities & service road",("yjn","C"):"Affected property C (29L) – demolition, utilities & service road"}
SL={"yjn":"Kukatpally Y Jn – enabling works","yfo":"Kukatpally Y Jn flyover","idl":"IDL Jn – enabling works","idlfo":"IDL Jn flyover"}
R=[r['data'] for r in L('ky_acts.json')]
def num(x):
    try:return float(x)
    except:return 0
def apc(r):return round(num(r.get('done'))/num(r['total'])*100) if num(r.get('total'))>0 else round(num(r.get('pct')))
ky=[]
for s in SL:
    groups=[]
    for g in sorted([r for r in R if r.get('s')==s and r.get('k')=='g'],key=lambda r:num(r.get('ord'))):
        acts=sorted([r for r in R if r.get('s')==s and r.get('g')==g['g'] and r.get('k')!='g'],key=lambda r:num(r.get('ord')))
        aa=[r for r in acts if r.get('k')=='a']
        groups.append(dict(no=g.get('no',''),n=GFIX.get((s,g['g']),clean(g['name'])),tgt=g.get('tgt',''),pc=round(sum(apc(r) for r in aa)/len(aa),1) if aa else 0,
          acts=[dict(no=r.get('no',''),n=clean(r['name']),k=r.get('k'),pc=apc(r),st=('Completed' if apc(r)>=100 else r.get('st','')),pf=r.get('pf','')) for r in acts]))
    if groups:ky.append(dict(id=s,n=SL[s],pc=round(sum(g['pc'] for g in groups)/len(groups),1),groups=groups))
DATA=dict(updated=UPD,am=am,fs=fs,ky=ky)
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl=open(os.path.join(root,'tools','template.html')).read()
open(os.path.join(root,'index.html'),'w').write(tpl.replace('/*DATA*/null',json.dumps(DATA,ensure_ascii=False)))
print("built",UPD,"AM",am_over,"FS",fs_over,"KY",[k['pc'] for k in ky])

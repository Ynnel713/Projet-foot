import glob,re,os,subprocess,sys
I=".scratch/v2-realisme/issues/"
def load(ref=None):
    T={}
    if ref:
        names=subprocess.run(["git","ls-tree","--name-only",ref,I],capture_output=True,text=True).stdout.split()
        get=lambda p: subprocess.run(["git","show",f"{ref}:{p}"],capture_output=True,text=True).stdout
    else:
        names=glob.glob(I+"*.md"); get=lambda p: open(p,encoding="utf-8").read()
    for p in names:
        m=re.match(r"(\d+[a-z0-9]*)-",os.path.basename(p))
        if m: T[m.group(1)]=get(p)
    T["22a"]=get(".scratch/v2-collectif/issues/22a-calibration-volumes-et-passes.md")
    return T
def field(s,name):
    m=re.search(rf"\*\*{name}\*\*(.*?)(?=\*\*Bloque|\*\*Blocked|\*\*Status|\n\n|$)",s,re.S); return m.group(1) if m else ""
def ids(txt,T):
    out=set()
    for full in re.findall(r"v2-collectif/22a",txt): out.add("22a")
    for t in re.findall(r"v2-realisme/(\d{2}[a-z]?\d?[a-z]?\d?)(?![\w])",txt):
        if t in T: out.add(t)
    txt=re.sub(r"`?v2-[a-z-]+/[0-9a-z]+`?","",txt)
    for t in re.findall(r"(?<![\w/.])(\d{2}[a-z]?\d?[a-z]?\d?)(?![\w])",txt):
        if t in T: out.add(t)
    return out
def closed(s): return bool(re.search(r"^\*\*Status:\*\* (fusionné|livré|clos|découpé)",s,re.M))
def bad(T,scope):
    res=set()
    for t in scope:
        s=T[t]
        if closed(s) and t!="22a": continue
        B=ids(field(s,"Blocked by:"),T)-{t}
        K=ids(field(s,"Bloque :"),T)-{t}
        if t=="22a": B=ids(field(s,"Blocked by:"),T)-{t}; K=set()
        for x in B:
            if x=="22a" or closed(T[x]): continue
            if t not in ids(field(T[x],"Bloque :"),T): res.add(f"{t} attend {x}, mais {x} ne le bloque pas")
        for y in K:
            if closed(T[y]) and y!="22a": continue
            if t not in ids(field(T[y],"Blocked by:"),T): res.add(f"{t} bloque {y}, mais {y} ne l'attend pas")
    return res
scope=sys.argv[1].split(",")
cur=load(); base=load("HEAD")
now=bad(cur,scope); old=bad(base,[t for t in scope if t in base])
print("écarts actuels :",len(now)); 
for x in sorted(now): print(("  [déjà sur la base] " if x in old else "  [NOUVEAU] ")+x)

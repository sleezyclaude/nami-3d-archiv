import json, subprocess, numpy as np, soundfile as sf
TEMPO=1.12; MAXP=0.35
W=[("Ich",0,.16),("wache",.267,.48),("jede",.56,.8),("Nacht",.88,1.12),("dreiundzwanzig",1.2,2.08),("Mal",2.16,2.32),("auf",2.4,3.12),("Ohren",3.2,3.44),("hoch",3.48,4.08),("alles",4.2,4.32),("checken",4.4,5.12),("weiterschlafen",5.24,6.24)]
subprocess.run(["ffmpeg","-loglevel","error","-y","-i","/tmp/f22v/new/takeR.mp3","-ac","1","-ar","48000","/tmp/f22v/work/r.wav"],check=True)
v,sr=sf.read("/tmp/f22v/work/r.wav")
hop=int(sr*.005); env=np.array([np.sqrt(np.mean(v[i:i+hop]**2)) for i in range(0,len(v)-hop,hop)])
thr=max(env.max()*0.02,np.percentile(env,25)*1.8)
sp=env>thr; idx=np.where(sp)[0]; a=max(0,idx[0]*.005-.04); b=min(len(v)/sr,idx[-1]*.005+.08)
# runs
runs=[];i=0
while i<len(sp):
    if sp[i]:
        j=i
        while j<len(sp) and sp[j]: j+=1
        runs.append([i,j]); i=j
    else: i+=1
m=[]
for r in runs:
    if m and r[0]-m[-1][1]<16: m[-1][1]=r[1]
    else: m.append(r)
runs=[(x*.005,y*.005) for x,y in m]
print("runs",[(round(x,2),round(y,2)) for x,y in runs])
pieces=[];last=a
for (x0,x1),(y0,y1) in zip(runs,runs[1:]):
    gap=y0-x1; keep=MAXP*TEMPO
    if gap>keep: pieces.append((last,x1+keep/2)); last=y0-keep/2
pieces.append((last,b))
seg=np.concatenate([v[int(p*sr):int(q*sr)] for p,q in pieces]).copy()
f=int(.012*sr); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
sf.write("/tmp/f22v/work/seg.wav",seg,sr)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i","/tmp/f22v/work/seg.wav","-filter:a",f"atempo={TEMPO}","/tmp/f22v/work/seg2.wav"],check=True)
s2,_=sf.read("/tmp/f22v/work/seg2.wav")
def mp(t):
    acc=0
    for p,q in pieces:
        if t<=q: return (acc+max(0,t-p))/TEMPO
        acc+=q-p
    return acc/TEMPO
full,sr2=sf.read("/tmp/f22v/f22_full.wav"); assert sr2==sr
if full.ndim>1: full=full.mean(1)
J=json.load(open("/tmp/f22v/f22_full_words.json"))
L4=[l for l in J["lines"] if l["line"]==4][0]
t0,t1=L4["t0"],L4["t1"]
newlen=len(s2)/sr; delta=newlen-(t1-t0)
print("old",t1-t0,"new",newlen,"delta",delta)
out=np.concatenate([full[:int(t0*sr)],s2,full[int(t1*sr):]])
words=[]
for w in J["words"]:
    if w["line"]==4: continue
    if w["t0"]>t1-0.01: w=dict(w,t0=round(w["t0"]+delta,3),t1=round(w["t1"]+delta,3))
    words.append(w)
new4=[{"w":n,"t0":round(t0+mp(s)-0.03,3),"t1":round(t0+mp(e)-0.03,3),"line":4} for n,s,e in W]
words=sorted(words+new4,key=lambda w:w["t0"])
lines=[]
for l in J["lines"]:
    l=dict(l)
    if l["line"]==4: l["text"]="Ich wache jede Nacht dreiundzwanzig Mal auf. Ohren hoch, alles checken, weiterschlafen."; l["t1"]=round(t0+newlen,3)
    elif l["t0"]>t1-0.01: l["t0"]=round(l["t0"]+delta,3); l["t1"]=round(l["t1"]+delta,3)
    lines.append(l)
dur=round(len(out)/sr,3)
sf.write("/tmp/f22v/work/f22_full.wav",out,sr)
json.dump({"lines":lines,"words":words,"dur":dur},open("/tmp/f22v/work/f22_full_words.json","w"),ensure_ascii=False)
print("dur",dur); [print(l["line"],l["t0"],l["t1"]) for l in lines]; print(new4)

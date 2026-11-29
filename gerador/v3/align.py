import re, json
exec(open('script.py').read())
sil=[tuple(map(float,l.split()[:2])) for l in open('sil.txt')]
import subprocess
DUR=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","narr.mp3"]))
# speech intervals
sp=[];t=0
for a,b in sil:
    if a>t+0.02: sp.append((t,a))
    t=b
if t<DUR: sp.append((t,DUR))
start_speech=sp[0][0]; end_speech=sp[-1][1]
# sentences
sents=[]  # (para, words[(w,hl)])
for pi,p in enumerate(PARAS):
    for s in re.split(r'(?<=[.?!])\s+', p.strip()):
        toks=[]; hl=False
        for w in s.split():
            st=w.startswith('*') or w.startswith('"*') ; 
            if '*' in w and w.count('*')==2: toks.append((w.replace('*',''),True)); continue
            if '*' in w:
                if not hl: hl=True; toks.append((w.replace('*',''),True))
                else: toks.append((w.replace('*',''),True)); hl=False
                continue
            toks.append((w,hl))
        sents.append((pi,toks))
L=[sum(len(w)+1 for w,_ in t) for _,t in sents]
# cumulative speech time function
tot_sp=sum(b-a for a,b in sp)
def sp_to_t(x):  # speech-seconds -> wall time
    for a,b in sp:
        if x<=b-a: return a+x
        x-=b-a
    return DUR
cum=0;exp=[]
for l in L[:-1]:
    cum+=l; exp.append(sp_to_t(cum/sum(L)*tot_sp))
cand=[(a+b)/2 for a,b in sil if a>start_speech and b<end_speech]
n,m=len(exp),len(cand)
INF=1e18
dp=[[INF]*(m+1) for _ in range(n+1)];bk=[[0]*(m+1) for _ in range(n+1)]
for j in range(m+1): dp[0][j]=0
for i in range(1,n+1):
    for j in range(i,m+1):
        best=dp[i][j-1];arg=-1
        c=dp[i-1][j-1]+(cand[j-1]-exp[i-1])**2
        if c<best: best=c;arg=j-1
        dp[i][j]=best;bk[i][j]=arg if arg>=0 else -2
# backtrack
ch=[];i,j=n,m
while i>0:
    if bk[i][j]==-2: j-=1
    else: ch.append(cand[bk[i][j]]); i-=1; j-=1
ch=ch[::-1]
bounds=[start_speech]+ch+[end_speech]
words=[];sent_t=[]
for k,(pi,toks) in enumerate(sents):
    s0,s1=bounds[k],bounds[k+1]
    iv=[(max(a,s0),min(b,s1)) for a,b in sp if min(b,s1)-max(a,s0)>0.03]
    tl=sum(b-a for a,b in iv); lens=[len(w)+2 for w,_ in toks]; T=sum(lens); c=0
    for (w,h),l in zip(toks,lens):
        x=c/T*tl; c+=l
        for a,b in iv:
            if x<=b-a: tt=a+x;break
            x-=b-a
        words.append({'w':w,'h':h,'t':round(tt,3),'p':pi})
    sent_t.append((pi,s0))
pstart=[]
for pi in range(len(PARAS)):
    pstart.append(min(s for p,s in sent_t if p==pi))
pstart[0]=0.0
json.dump({'words':words,'scenes':pstart,'dur':DUR},open('align.json','w'),ensure_ascii=False,indent=0)
for pi,s in enumerate(pstart): print(pi+1,round(s,2), PARAS[pi][:40])
print(len(words),'words; dev', [round(c-e,2) for c,e in zip(ch,exp)])

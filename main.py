import json,os,urllib.request as U
E=os.environ.get("MAKEFUN_ENV_URL","").rstrip("/")
RC=[];ID=[-1]*64;NB=[];NM=[]
for i in range(32):
 r=i//4;k=i%4;c=2*k+(r&1);RC.append((r,c));ID[r*8+c]=i;NM.append(chr(97+c)+str(r+1))
for i in range(32):
 r,c=RC[i];t=[]
 for dr,dc in((-1,-1),(-1,1),(1,-1),(1,1)):
  r2,c2=r+dr,c+dc;t.append(ID[r2*8+c2]if 0<=r2<8 and 0<=c2<8 else-1)
 NB.append(t)
def gen(bd,t,cap=False):
 B=t=='b';ms=[]
 def df(i,p,ds,pa):
  ex=False
  for d in ds:
   m=NB[i][d]
   if m<0:continue
   l=NB[m][d]
   if l<0:continue
   q=bd[m]
   if q=='.'or(q in'bB')==B or bd[l]!='.':continue
   ex=True;bd[i]='.';bd[m]='.';bd[l]=p;pa.append(l)
   if(not p.isupper())and((B and RC[l][0]==7)or(not B and RC[l][0]==0)):ms.append(tuple(pa))
   else:df(l,p,ds,pa)
   pa.pop();bd[i]=p;bd[m]=q;bd[l]='.'
  if not ex and len(pa)>1:ms.append(tuple(pa))
 for i,p in enumerate(bd):
  if p=='.'or(p in'bB')!=B:continue
  ds=(0,1,2,3)if p.isupper()else((2,3)if B else(0,1))
  df(i,p,ds,[i])
 if ms or cap:return ms
 for i,p in enumerate(bd):
  if p=='.'or(p in'bB')!=B:continue
  ds=(0,1,2,3)if p.isupper()else((2,3)if B else(0,1))
  for d in ds:
   j=NB[i][d]
   if j>=0 and bd[j]=='.':ms.append((i,j))
 return ms
def ap(bd,m,t,nc):
 nb=bd[:];p=nb[m[0]];nb[m[0]]='.'
 for a,z in zip(m,m[1:]):
  if abs(RC[a][0]-RC[z][0])==2:nb[ID[(RC[a][0]+RC[z][0])//2*8+(RC[a][1]+RC[z][1])//2]]='.'
 r=RC[m[-1]][0]
 if p=='b'and r==7:p='B'
 elif p=='w'and r==0:p='W'
 nb[m[-1]]=p
 return nb,(0 if len(m)>1 else nc+1)
def ev(bd):
 s=0
 for i,p in enumerate(bd):
  if p=='.':continue
  r,c=RC[i];u=min(r,7-r)+min(c,7-c)
  if p=='b':s+=100+r*6+(15 if r==6 else 0)+(8 if r==0 else 0)
  elif p=='B':s+=262+3*u
  elif p=='w':s-=100+(7-r)*6+(15 if r==1 else 0)+(8 if r==7 else 0)
  else:s-=260+3*u
 return s
INF=10**9
def qs(bd,t,a,be,nc,pl=0):
 if nc>=40 or pl>12:return ev(bd)*(1 if t=='b'else-1)
 v=ev(bd)*(1 if t=='b'else-1)
 if v>=be:return be
 if v>a:a=v
 ms=gen(bd,t,True)
 if not ms:return v
 ms.sort(key=lambda m:-len(m))
 for m in ms:
  nb,n2=ap(bd,m,t,nc);o='w'if t=='b'else'b'
  x=-qs(nb,o,-be,-a,n2,pl+1)
  if x>=be:return be
  if x>a:a=x
 return a
def ab(bd,t,d,a,be,nc,pl=0):
 if nc>=40:return 0
 ms=gen(bd,t)
 if not ms:return -100000+pl
 if d==0:return qs(bd,t,a,be,nc)
 ms.sort(key=lambda m:(-len(m),-(RC[m[-1]][0]if t=='b'else 7-RC[m[-1]][0])))
 bt=-INF;o='w'if t=='b'else'b'
 for m in ms:
  nb,n2=ap(bd,m,t,nc)
  x=0 if n2>=40 else -ab(nb,o,d-1,-be,-a,n2,pl+1)
  if x>bt:bt=x
  if x>a:a=x
  if a>=be:break
 return bt
def choose(pos):
 ps=pos.split();bd=list(ps[0]);t=ps[1];nc=int(ps[2])if len(ps)>2 else 0
 ms=gen(bd,t)
 if not ms:return None
 if len(ms)==1:return ''.join(NM[s]for s in ms[0])
 n=sum(1 for p in bd if p!='.')
 d=6 if n>=16 else(8 if n>=10 else 10)
 ms.sort(key=lambda m:(-len(m),-(RC[m[-1]][0]if t=='b'else 7-RC[m[-1]][0])))
 bt=-INF;bm=ms[0];a=-INF;o='w'if t=='b'else'b'
 for m in ms:
  nb,n2=ap(bd,m,t,nc)
  x=0 if n2>=40 else -ab(nb,o,d-1,-INF,-a,n2)
  if x>bt:bt=x;bm=m
  if x>a:a=x
 return ''.join(NM[s]for s in bm)
def post(p,o):
 q=U.Request(E+p,data=json.dumps(o).encode(),headers={"Content-Type":"application/json"})
 return json.loads(U.urlopen(q,timeout=30).read().decode())
try:
 r=post("/game",{})
 while r.get("status")!="done":
  if r.get("status")=="your_move"and"position"in r:
   mv=choose(r["position"])
   if not mv:break
   r=post("/move",{"game":r["game"],"move":mv})
   if"position"not in r and r.get("status")!="done":r=post("/game",{})
  else:r=post("/game",{})
except Exception:
 pass

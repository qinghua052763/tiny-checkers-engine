import json,os,sys,urllib.request,urllib.error
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh";S=[[-1]*4 for _ in range(32)];J=[[-1]*4 for _ in range(32)]
for q in range(32):
 r=q//4;f=(q%4)*2+(r%2)
 for d,(dr,df) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r1=r+dr;f1=f+df
  if 0<=r1<8 and 0<=f1<8:S[q][d]=r1*4+(f1//2)
  r2=r+2*dr;f2=f+2*df
  if 0<=r2<8 and 0<=f2<8:J[q][d]=r2*4+(f2//2)
sn=lambda q:F[(q%4)*2+(q//4)%2]+str(q//4+1)
so=lambda n:(int(n[1])-1)*4+(ord(n[0])-97)//2
cr=lambda s,q:q>=28 if s==0 else q<4
# precompute eval tables: VAL[piece][sq] signed (black positive)
VAL=[[0]*32 for _ in range(7)]
for sq in range(32):
 r=sq//4;f=(sq%4)*2+(r%2)
 # black man
 adv=r;v=100+adv*6
 if adv==6:v+=15
 if r==0:v+=8
 VAL[1][sq]=v
 # white man (mirrored)
 adv2=7-r;v2=100+adv2*6
 if adv2==6:v2+=15
 if r==7:v2+=8
 VAL[5][sq]=-v2
 # kings
 kv=260+(6-abs(2*f-7))+(6-abs(2*r-7))
 VAL[2][sq]=kv;VAL[6][sq]=-kv
def post(p,b):
 q=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
def parse(pos):
 s=pos.split();b=[0]*32;mp={'.':0,'b':1,'B':2,'w':5,'W':6}
 for i,ch in enumerate(s[0]):b[i]=mp[ch]
 return b,0 if s[1]=='b' else 1,int(s[2])
def caps(bd,sd):
 res=[]
 def dfs(b,sq,pc,path):
  k=(pc&3)==2;ds=range(4) if k else (range(2) if sd==0 else range(2,4));fd=False
  for d in ds:
   m=S[sq][d];l=J[sq][d]
   if m<0 or l<0:continue
   if b[m]==0 or (b[m]>>2)==sd:continue
   if b[l]!=0:continue
   fd=True;nb=b[:];nb[sq]=0;nb[m]=0;nb[l]=pc;np=path+(l,)
   if not k and cr(sd,l):res.append(np)
   else:dfs(nb,l,pc,np)
  if not fd and len(path)>1:res.append(path)
 for sq in range(32):
  p=bd[sq]
  if p and (p>>2)==sd:dfs(bd,sq,p,(sq,))
 return res
def quiets(bd,sd):
 res=[]
 for sq in range(32):
  p=bd[sq]
  if not p or (p>>2)!=sd:continue
  k=(p&3)==2;ds=range(4) if k else (range(2) if sd==0 else range(2,4))
  for d in ds:
   t=S[sq][d]
   if t>=0 and bd[t]==0:res.append((sq,t))
 return res
def gen(bd,sd):
 c=caps(bd,sd);return c if c else quiets(bd,sd)
def apply(bd,sd,path):
 nb=bd[:];pc=nb[path[0]];nb[path[0]]=0
 for i in range(len(path)-1):
  a=path[i];b=path[i+1];ra=a//4;rb=b//4
  if abs(ra-rb)==2:
   rm=(ra+rb)//2;fa=(a%4)*2+(ra%2);fb=(b%4)*2+(rb%2);nb[rm*4+(fa+fb)//4]=0
 e=path[-1]
 if (pc&3)==1 and cr(sd,e):pc=2|(sd<<2)
 nb[e]=pc;return nb
def iscap(p):return len(p)>2 or (len(p)==2 and abs(p[0]//4-p[1]//4)==2)
def ev(bd):
 s=0
 for sq,p in enumerate(bd):
  if p:s+=VAL[p][sq]
 return s
def search(bd,sd,dp,al,be,pl,nc):
 if nc>=40:return 0
 if dp==0:
  c=caps(bd,sd)
  if not c:
   e=ev(bd);return e if sd==0 else -e
  e=ev(bd);st=e if sd==0 else -e
  if st>=be:return be
  if st>al:al=st
  best=st;c.sort(key=lambda p:-len(p))
  for path in c:
   nb=apply(bd,sd,path);v=-search(nb,1-sd,0,-be,-al,pl+1,0)
   if v>best:best=v
   if v>al:al=v
   if al>=be:break
  return best
 mv=gen(bd,sd)
 if not mv:return -10000+pl
 best=-10**9
 for path in mv:
  nb=apply(bd,sd,path);n2=0 if iscap(path) else nc+1;v=-search(nb,1-sd,dp-1,-be,-al,pl+1,n2)
  if v>best:best=v
  if v>al:al=v
  if al>=be:break
 return best
def choose(pos,legal):
 bd,sd,nc=parse(pos);cand=[tuple(so(m[i:i+2]) for i in range(0,len(m),2)) for m in legal]
 if len(cand)==1:return legal[0]
 pc=sum(1 for p in bd if p);dp=6 if pc>8 else 8 if pc>4 else 10;best=-10**9;bm=cand[0];al=-10**9;be=10**9
 cand.sort(key=lambda p:(-len(p),-1 if cr(sd,p[-1]) else 0,p))
 for path in cand:
  nb=apply(bd,sd,path);n2=0 if iscap(path) else nc+1;v=-search(nb,1-sd,dp-1,-be,-al,1,n2)
  if v>best:best=v;bm=path
  if v>al:al=v
 return ''.join(sn(q) for q in bm)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
print(g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)

import os
import re,json,sys,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vmap import CODES
from lsgparse import load
F=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','bible_databases','formats','json','FreJND.json')))['books']
def norm(t):
    t=unicodedata.normalize('NFD',t.lower()); t=''.join(c for c in t if unicodedata.category(c)!='Mn')
    return set(w for w in re.findall(r'[a-z]+',t) if len(w)>3)
def align(code):
    V,_=load(code); bi=CODES.index(code)
    L=[(c,v,norm(t)) for (c,v),(t,x) in sorted(V.items())]
    Dv=[(ci+1,x['verse'],norm(x['text'])) for ci,ch in enumerate(F[bi]['chapters']) for x in ch['verses']]
    lc={};dc={}
    for c,v,_ in L: lc[c]=lc.get(c,0)+1
    for c,v,_ in Dv: dc[c]=dc.get(c,0)+1
    if lc==dc: return None  # identical structure → identity
    n,m=len(L),len(Dv)
    def sim(a,b):
        if not a or not b: return 0
        return len(a&b)/len(a|b)
    # banded DP
    import math
    NEG=-1e9; band=60
    S={}; P={}
    S[(0,0)]=0
    for i in range(n+1):
        jlo=max(0,int(i*m/n)-band); jhi=min(m,int(i*m/n)+band)
        for j in range(jlo,jhi+1):
            if (i,j)==(0,0): continue
            best=NEG;arg=None
            if i>0 and j>0 and (i-1,j-1) in S:
                s=S[(i-1,j-1)]+sim(L[i-1][2],Dv[j-1][2]); 
                if s>best: best,arg=s,'m'
            if i>0 and (i-1,j) in S:
                s=S[(i-1,j)]-0.05
                if s>best: best,arg=s,'l'
            if j>0 and (i,j-1) in S:
                s=S[(i,j-1)]-0.05
                if s>best: best,arg=s,'d'
            if arg: S[(i,j)]=best;P[(i,j)]=arg
    i,j=n,m; l2d={}; d2l={}
    while i>0 or j>0:
        a=P[(i,j)]
        if a=='m': l2d[L[i-1][:2]]=Dv[j-1][:2]; d2l[Dv[j-1][:2]]=L[i-1][:2]; i-=1;j-=1
        elif a=='l': i-=1
        else: j-=1
    # fill unmatched with nearest previous
    last=None
    for c,v,_ in L:
        k=(c,v)
        if k in l2d: last=l2d[k]
        elif last: l2d[k]=last
    last=None
    for c,v,_ in Dv:
        k=(c,v)
        if k in d2l: last=d2l[k]
        elif last: d2l[k]=last
    return l2d,d2l
if __name__=='__main__':
    for code,keys in [('JOL',[(2,28),(2,32),(3,1)]),('MAL',[(4,2),(4,6),(3,18)]),('GEN',[(31,55),(32,1),(32,32)]),('MRK',[(9,50),(9,51),(10,1)]),('JOB',[(39,30),(40,1),(41,1)]),('DAN',[(4,1),(4,37),(5,31),(6,1)])]:
        r=align(code); l2d,d2l=r
        print(code,[(k,l2d.get(k)) for k in keys])

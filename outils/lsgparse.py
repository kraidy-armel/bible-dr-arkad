import os
import re,glob,json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vmap import CODES
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','lsg','p.sfm','')
_cache={}
PARS={}
def load(code):
    if code in _cache: return _cache[code]
    f=[x for x in glob.glob(D+'*.sfm') if re.search(r'-\d\d-'+code+r'\.p\.sfm$',x)][0]
    txt=open(f,encoding='utf-8').read()
    chap=0; verses={}; marks=[]; pend=[]; cur=None; PAR=set(); ppar=False
    for line in txt.split('\n'):
        m=re.match(r'\\(\w+)\s?(.*)',line)
        if not m:
            if cur and line.strip(): verses[cur]+=' '+line.strip()
            continue
        tag,rest=m.groups()
        if tag=='c': chap=int(rest.split()[0]); cur=None; continue
        if tag in('s','s1','s2'): pend.append(['s',rest.strip()]); continue
        if tag=='r': pend.append(['r',rest.strip()]); continue
        if chap==0: continue
        if tag in ('p','m','pi','pi1','q','q1','q2','li','nb','pmo','pc'): ppar=True
        segs=re.split(r'\\v (\d+)\s','\\v '+rest if tag=='v' else rest)
        if cur and segs[0].strip(): verses[cur]+=' '+segs[0]
        for i in range(1,len(segs),2):
            cur=(chap,int(segs[i])); verses[cur]=segs[i+1]
            if ppar: PAR.add(cur); ppar=False
            for p in pend: marks.append(p+[cur])
            pend=[]
    out={}
    for k,t in verses.items():
        xs=re.findall(r'\\xt (.*?)\s*\\x\*',t)
        clean=re.sub(r'\\x .*?\\x\*','',t)
        clean=re.sub(r'\\f .*?\\f\*','',clean)
        clean=re.sub(r'\\[a-z0-9]+\*?',' ',clean)
        clean=re.sub(r'\s+',' ',clean).strip()
        clean=re.sub(r'\s+([,.;:!?)])',r'\1',clean)
        out[k]=(clean,xs)
    _cache[code]=(out,marks)
    PARS[code]=PAR
    return out,marks
AB={'Ge':'GEN','Ex':'EXO','Lé':'LEV','No':'NUM','De':'DEU','Jos':'JOS','Jg':'JDG','Ru':'RUT','1 S':'1SA','2 S':'2SA','1 R':'1KI','2 R':'2KI','1 Ch':'1CH','2 Ch':'2CH','Esd':'EZR','Né':'NEH','Est':'EST','Job':'JOB','Ps':'PSA','Pr':'PRO','Ec':'ECC','Ca':'SNG','És':'ISA','Jé':'JER','La':'LAM','Éz':'EZK','Da':'DAN','Os':'HOS','Joë':'JOL','Am':'AMO','Ab':'OBA','Jon':'JON','Mi':'MIC','Na':'NAM','Ha':'HAB','So':'ZEP','Ag':'HAG','Za':'ZEC','Mal':'MAL','Mt':'MAT','Mc':'MRK','Lu':'LUK','Jn':'JHN','Ac':'ACT','Ro':'ROM','1 Co':'1CO','2 Co':'2CO','Ga':'GAL','Ép':'EPH','Ph':'PHP','Col':'COL','1 Th':'1TH','2 Th':'2TH','1 Ti':'1TI','2 Ti':'2TI','Tit':'TIT','Phm':'PHM','Hé':'HEB','Ja':'JAS','1 Pi':'1PE','2 Pi':'2PE','1 Jn':'1JN','2 Jn':'2JN','3 Jn':'3JN','Jude':'JUD','Jud':'JUD','Ap':'REV'}
BRX='|'.join(sorted(map(re.escape,AB),key=len,reverse=True))
CH=r'v\.\s*\d+(?:\s*[-–]\s*\d+)?(?:,\s*\d+(?:\s*[-–]\s*\d+)?)*|'+r'\d+(?::\d+(?:\s*[-–]\s*\d+(?::\d+)?)?(?:,\s*\d+(?:\s*[-–]\s*\d+)?)*)?'
CH='(?:'+CH+')'
RX=re.compile(r'(?<![\wÀ-ÿ])('+BRX+r')\s+('+CH+r'(?:;\s*'+CH+r')*)')
def verses_of(code,piece):
    V,_=load(code); piece=piece.replace(' ','')
    if piece.startswith('v.'): piece='1:'+piece[2:]
    elif code in ('JUD','PHM','OBA','2JN','3JN') and ':' not in piece: piece='1:'+piece
    m=re.match(r'^(\d+)(?::(.*))?$',piece); c=int(m.group(1)); vs=m.group(2)
    out=[]
    if vs is None:
        out=[(c,n) for (cc,n) in sorted(V) if cc==c]
    else:
        for part in vs.split(','):
            mm=re.match(r'^(\d+)(?:[-–](\d+)(?::(\d+))?)?$',part)
            a=int(mm.group(1))
            if mm.group(3):  # cross-chapter a – c2:v2
                c2,v2=int(mm.group(2)),int(mm.group(3))
                out+=[(c,n) for (cc,n) in sorted(V) if cc==c and n>=a]
                for cc in range(c+1,c2+1): out+=[(cc,n) for (x,n) in sorted(V) if x==cc and (cc<c2 or n<=v2)]
            else:
                z=int(mm.group(2)) if mm.group(2) else a
                out+=[(c,n) for n in range(a,z+1)]
    res=[]
    for k in out:
        if k not in V: return None
        res.append(k)
    return res
def tokens(s):
    """split a LSG reference string into text and ref pieces"""
    segs=[]; pos=0; bad=[]
    for m in RX.finditer(s):
        if m.start()>pos: segs.append([s[pos:m.start()]])
        book=m.group(1); code=AB[book]
        body=m.group(2); off=m.start(2)
        parts=[p for p in re.finditer(r'[^;]+',body)]
        first=True
        for p in parts:
            txt=p.group(0); lead=len(txt)-len(txt.lstrip())
            if p.start()>0:
                segs.append([body[prev_end:p.start()+lead]])
            piece=txt.strip()
            vv=verses_of(code,piece)
            if not vv: bad.append(book+' '+piece); segs.append([(book+' ' if first else '')+piece]); 
            else:
                Vt,_=load(code)
                lab=book+' '+piece
                segs.append([(book+' ' if first else '')+piece,lab,code,vv[0][0],vv[0][1],[[c,n,Vt[(c,n)][0]] for c,n in vv]])
            first=False; prev_end=p.start()+lead+len(piece)
        pos=m.end()
    if pos<len(s): segs.append([s[pos:]])
    return segs,bad
if __name__=='__main__':
    v,mk=load('EPH')
    for x in mk: print(x)
    for s in ['V. 1-2: cf. Ac 18:19-21; 19; 20:17, etc.','Col 1:11; 3:12. 1 Th 5:14.','V. 1-16: cf. Col 3:12-14. (Ro 12:4-8. 1 Co 12:4-31.)']:
        t,b=tokens(s); print([x[0] for x in t], [x[1] for x in t if len(x)>1], b)

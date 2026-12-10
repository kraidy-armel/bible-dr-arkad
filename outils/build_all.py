import json,os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lsgparse
from lsgparse import load,RX,AB,verses_of
from vmap import CODES,eng2org,M as ENGMAP
from align import align,F
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'data')
os.makedirs(OUT+'/darby',exist_ok=True);os.makedirs(OUT+'/lsg',exist_ok=True);os.makedirs(OUT+'/ref',exist_ok=True)
NAMES=["Genèse","Exode","Lévitique","Nombres","Deutéronome","Josué","Juges","Ruth","1 Samuel","2 Samuel","1 Rois","2 Rois","1 Chroniques","2 Chroniques","Esdras","Néhémie","Esther","Job","Psaumes","Proverbes","Ecclésiaste","Cantique des cantiques","Ésaïe","Jérémie","Lamentations","Ézéchiel","Daniel","Osée","Joël","Amos","Abdias","Jonas","Michée","Nahum","Habakuk","Sophonie","Aggée","Zacharie","Malachie","Matthieu","Marc","Luc","Jean","Actes","Romains","1 Corinthiens","2 Corinthiens","Galates","Éphésiens","Philippiens","Colossiens","1 Thessaloniciens","2 Thessaloniciens","1 Timothée","2 Timothée","Tite","Philémon","Hébreux","Jacques","1 Pierre","2 Pierre","1 Jean","2 Jean","3 Jean","Jude","Apocalypse"]
ABR="Gn Ex Lv Nb Dt Jos Jg Rt 1S 2S 1R 2R 1Ch 2Ch Esd Né Est Jb Ps Pr Ec Ct És Jr Lm Éz Dn Os Jl Am Ab Jon Mi Na Ha So Ag Za Ml Mt Mc Lc Jn Ac Rm 1Co 2Co Ga Ép Ph Col 1Th 2Th 1Tm 2Tm Tt Phm Hé Jc 1P 2P 1Jn 2Jn 3Jn Jude Ap".split()
LSGAB={v:k for k,v in AB.items() if k!='Jud'}
FIXED=[]
import proposals
TYPO={(w.replace(' (péricope)',''),o):n for w,o,n,c in proposals.P if n and c in('sûr','probable') and '(' not in n}
ENGBOOKS={'EXO','LEV','NUM','DEU','JER','DAN','JOL','JON','NAM','MAL'}
ALIGN={c:align(c) for c in CODES}
def eng_fix(code,vv):
    out=[];ch=False
    for c,v in vv:
        k=(code,c,v)
        if k in ENGMAP and ENGMAP[k]!=k:
            o=ENGMAP[k][1:]; al=ALIGN[code]
            f=al[1].get(o,o) if al else o
            if f!=(c,v): ch=True
            out.append(f)
        else: out.append((c,v))
    return out,ch
SINGLE=('JUD','PHM','OBA','2JN','3JN')
def resolve(code,piece,ctx):
    V,_=load(code)
    p=piece.replace(' ','')
    if p.startswith('v.') and code not in SINGLE and ctx and ctx[0]==code:
        try:
            vv=verses_of(code,f'{ctx[1]}:'+p[2:])
            if vv: return vv,'même chapitre'
        except Exception: pass
    try:
        vv=verses_of(code,piece)
        if vv:
            if code in ENGBOOKS:
                f,ch=eng_fix(code,vv)
                V2,_=load(code)
                if ch and all(k in V2 for k in f): return f,'numérotation'
            return vv,None
    except Exception: pass
    m=re.match(r'^(\d+):(.+)$',p)
    if not m: return None,None
    c=int(m.group(1));out=[]
    for part in m.group(2).split(','):
        mm=re.match(r'^(\d+)(?:-(\d+))?$',part)
        if not mm: return None,None
        for v in range(int(mm.group(1)),int(mm.group(2) or mm.group(1))+1):
            if code=='ECC' and c==11 and v>8: k=(12,v-8)
            else: k=eng2org(code,c,v)[1:]
            if k not in V: return None,None
            out.append(k)
    return out,'numérotation'
def toks(s,bad,where,ctx=None):
    segs=[];pos=0
    wkey=where.replace(' (péricope)','')
    for m in RX.finditer(s):
        if m.start()>pos: segs.append([s[pos:m.start()]])
        book=m.group(1);code=AB[book];body=m.group(2);first=True;prev=0
        for p in re.finditer(r'[^;]+',body):
            txt=p.group(0);lead=len(txt)-len(txt.lstrip())
            if p.start()>0: segs.append([body[prev:p.start()+lead]])
            piece=txt.strip();disp=(book+' ' if first else '')+piece
            vv,how=resolve(code,piece,ctx)
            if not vv and (wkey,book+' '+piece) in TYPO:
                corr=TYPO[(wkey,book+' '+piece)]; allv=[];cc=None
                for part in corr.split(';'):
                    part=part.strip(); mm=re.match(r'^((?:\d )?\S+) (.+)$',part)
                    if mm and mm.group(1) in AB: cc=AB[mm.group(1)]; pp=mm.group(2)
                    else: pp=part
                    r2=verses_of(cc,pp) or []
                    allv+= r2
                if allv: vv=allv; code=cc; how='corrigé:'+corr; FIXED.append((where,book+' '+piece,'faute de frappe',corr))
            if how and vv: FIXED.append((where,book+' '+piece,how,f'{vv[0][0]}:{vv[0][1]}'+(f'-{vv[-1][1]}' if len(vv)>1 else '')))
            if not vv: bad.append((where,book+' '+piece)); segs.append([disp])
            else: segs.append([disp,book+' '+piece,code,[[c,n] for c,n in vv]]+([how] if how else []))
            first=False;prev=p.start()+lead+len(piece)
        pos=m.end()
    if pos<len(s): segs.append([s[pos:]])
    return segs
books=[];maps={};bad=[]
TSK_MIN=-100000
ENG_NAMES=[re.sub(r'^III ','3 ',re.sub(r'^II ','2 ',re.sub(r'^I ','1 ',b['name']))).replace('Revelation of John','Revelation') for b in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','bible_databases','formats','json','KJV.json')))['books']]
for bi,code in enumerate(CODES):
    V,marks=load(code)
    clean=lambda t:re.sub(r'’ (?=[A-ZÉÈÀ])','’',t.replace('*','')).strip()
    dch=[[clean(x['text']) for x in ch['verses']] for ch in F[bi]['chapters']]

    for ch in F[bi]['chapters']:
        assert [x['verse'] for x in ch['verses']]==list(range(1,len(ch['verses'])+1)),code
    nl=max(c for c,v in V)
    lch=[[None]*max([v for (cc,v) in V if cc==c] or [0]) for c in range(1,nl+1)]
    for (c,v),(t,x) in V.items(): lch[c-1][v-1]=t
    al=ALIGN[code]
    if al:
        l2d,d2l=al
        maps[code]={'l2d':{f'{a}:{b}':f'{c}:{d}' for (a,b),(c,d) in l2d.items() if (a,b)!=(c,d)},
                    'd2l':{f'{a}:{b}':f'{c}:{d}' for (a,b),(c,d) in d2l.items() if (a,b)!=(c,d)}}
        L2D=lambda k:l2d.get(k,k)
    else: L2D=lambda k:k
    M=[];R={}
    for typ,text,(c,v) in marks:
        dc,dv=L2D((c,v))
        seg=text if typ=='s' else toks(text,bad,f'{code} {c}:{v} (péricope)',(code,c))
        eq=None
        if typ=='r' and al:
            mm=re.match(r'^V\. (\d+)(?:-(\d+))?',text); mm2=re.match(r'^(\d+) v\. (\d+) à (\d+) v\. (\d+)',text)
            if mm: a=(c,int(mm.group(1))); z=(c,int(mm.group(2) or mm.group(1)))
            elif mm2: a=(int(mm2.group(1)),int(mm2.group(2))); z=(int(mm2.group(3)),int(mm2.group(4)))
            else: a=z=None
            if a and (a in V) and (z in V):
                da,dz=L2D(a),L2D(z)
                if (da,dz)!=(a,z): eq=f'{da[0]}:{da[1]}-{dz[1]}' if da[0]==dz[0] else f'{da[0]}:{da[1]}–{dz[0]}:{dz[1]}'
        M.append([typ,seg,dc,dv]+([eq] if eq else []))
    for (c,v),(t,xs) in sorted(V.items()):
        chips=[]
        for x in xs:
            for seg in toks(x,bad,f'{code} {c}:{v}',(code,c)):
                if len(seg)>1: chips.append(seg[1:])
        if chips:
            dc,dv=L2D((c,v)); R.setdefault(f'{dc}:{dv}',[]).extend(chips)
    dpar=[[] for _ in dch]
    for (pc,pv) in sorted(lsgparse.PARS.get(code,())):
        dc_,dv_=L2D((pc,pv))
        if dc_<=len(dch) and dv_ not in dpar[dc_-1]: dpar[dc_-1].append(dv_)
    # --- références TSK (OpenBible), toutes, sauf celles rejetées (votes négatifs) ---
    import build_data as BD
    _,tsk=BD.build(ENG_NAMES[bi],code,minvotes=TSK_MIN)
    T={}
    for dkey,items in tsk.items():
        keys=set()
        for it in items:
            tcode=it[1]; al=ALIGN[tcode]; V2,_=load(tcode)
            for n,_t in it[6]:
                d=(it[2],n); f=al[1].get(d,d) if al else d
                if f in V2: keys.add((tcode,)+f)
        ks=sorted(keys,key=lambda k:(CODES.index(k[0]),k[1],k[2]))
        out=[]
        for k in ks:
            if out and out[-1][0]==CODES.index(k[0]) and out[-1][1]==k[1]: out[-1][2].append(k[2])
            else: out.append([CODES.index(k[0]),k[1],[k[2]]])
        if out: T[dkey]=out
    json.dump({'t':dch,'p':dpar},open(f'{OUT}/darby/{code}.json','w'),ensure_ascii=False,separators=(',',':'))
    json.dump(lch,open(f'{OUT}/lsg/{code}.json','w'),ensure_ascii=False,separators=(',',':'))
    import intro as INTRO, fiches as FI
    I=INTRO.intro(code)
    plan=[]
    for t,rg,lv in I['plan']:
        mm=re.match(r'(\d+)(?::(\d+))?',rg); dc=dv=None
        if mm:
            pc=int(mm.group(1)); pv=int(mm.group(2) or 1)
            if (pc,pv) in V: dc,dv=L2D((pc,pv))
            elif pc<=len(dch): dc,dv=pc,1
        plan.append([t,rg,lv,dc,dv])
    INTRO_OUT={'f':FI.F.get(code,{}),'k':toks(I['keys'],bad,f'{code} intro',(code,1)) if I['keys'] else [],'p':I['paras'],'pl':plan}
    json.dump({'m':M,'r':R,'t':T,'i':INTRO_OUT},open(f'{OUT}/ref/{code}.json','w'),ensure_ascii=False,separators=(',',':'))
    books.append({'c':code,'n':NAMES[bi],'a':ABR[bi],'l':LSGAB[code],'ch':len(dch)})
json.dump({'books':books,'maps':maps},open(f'{OUT}/books.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(bad,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bad_refs.json'),'w'),ensure_ascii=False,indent=0)
json.dump(FIXED,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fixed_refs.json'),'w'),ensure_ascii=False,indent=0)
print('books',len(books),'maps',len(maps),'bad',len(bad),'fixed',len(FIXED))
# paquets pour le téléchargement hors connexion
sizes={}
for kind in ('darby','lsg','ref'):
    allb={b['c']:json.load(open(f'{OUT}/{kind}/{b["c"]}.json')) for b in books}
    s=json.dumps(allb,ensure_ascii=False,separators=(',',':'))
    open(f'{OUT}/all-{kind}.json','w').write(s); sizes[kind]=len(s.encode())
json.dump({'books':books,'maps':maps,'bundles':sizes},open(f'{OUT}/books.json','w'),ensure_ascii=False,separators=(',',':'))

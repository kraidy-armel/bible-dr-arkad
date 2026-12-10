"""Lexique hébreu/grec : data/strong/*.json (mots originaux de chaque verset, reliés au texte Darby),
data/lex/{h,g}.json (lexique) et data/conc/*.json (concordance).

Source : STEPBible TAHOT, TAGNT, TBESH, TBESG (Tyndale House, CC BY 4.0), dans sources/step/ (voir README).
Le lien entre un mot de Darby et le mot original est calculé ici (modèle IBM 1 dans les deux sens) :
seuls les liens réciproques et nets sont gardés.
"""
import json,os,re,sys,unicodedata,collections,glob
ICI=os.path.dirname(os.path.abspath(__file__));DATA=os.path.join(ICI,'..','data');SRC=os.path.join(ICI,'sources','step')
BOOKS=[b['c'] for b in json.load(open(os.path.join(DATA,'books.json'),encoding='utf8'))['books']]
STEP=dict(zip("Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev".split(),BOOKS))
DARBY={b:json.load(open(os.path.join(DATA,'darby',b+'.json'),encoding='utf8'))['t'] for b in BOOKS}
SKIP={'H853','G3588'} # marque d'objet hébraïque et article grec : sans intérêt pour l'étude

def heb(s):
    s=re.sub('[֑-ֽ֯־׀׃׆/\\\\׀]','',s);return s.strip()
def lire():
    eng,org=collections.defaultdict(list),collections.defaultdict(list)
    nest,trad=set(),collections.defaultdict(list) # versets du texte critique ; mots du seul texte reçu
    for f in sorted(glob.glob(os.path.join(SRC,'ta*.txt'))):
        g='tagnt' in f
        for l in open(f,encoding='utf8'):
            m=re.match(r'(\w{3})\.(\d+)\.(\d+)(?:[\(\[\{](\d+)\.(\d+)[\)\]\}])?#(\d+)=?(\S*)\t',l)
            if not m or m[1] not in STEP:continue
            c=l.split('\t');b=STEP[m[1]]
            if g:
                if not re.search('[NK]',m[7]):continue
                if 'N' in m[7]:nest.add((b,int(m[2]),int(m[3])))
                w=re.sub(r'\s*\(.*','',c[1]).strip(' ,.;·¶');st=re.findall(r'G\d+',c[3])
            else:
                w=heb(c[1]);st=re.findall(r'\{(H\d+)',c[4])
            for s in st[:1] if g else st:
                s=s[0]+str(int(s[1:]))
                if s in SKIP or int(s[1:])>=(9000 if s[0]=='H' else 6000):continue
                e=(b,int(m[2]),int(m[3]))
                if g and 'N' not in m[7]:trad[e].append((w,s));continue
                eng[e].append((w,s))
                o=(b,int(m[4]),int(m[5])) if m[4] else (b,int(m[2]),int(m[3]))
                org[o].append((w,s))
    for e,ws in trad.items(): # versets absents du texte critique (Mc 16:9-20, Jn 7:53-8:11…) : on prend le texte reçu
        if e not in nest:eng[e]+=ws;org[e]+=ws
    return eng,org

# ---- français : mots et racines grossières
STOP=set("le la les l un une des du de d et ou à a au aux en dans par pour sur sous avec sans que qu qui quoi dont où ne n pas point plus ni si se s ce c cet cette ces il elle ils elles on je j tu nous vous me m te t lui leur leurs y mon ma mes ton ta tes son sa ses notre nos votre vos est es suis sommes êtes sont était étaient fut furent sera seront serait soit soient être été ai as avons avez ont avait avaient eut eurent aura auront aurait avoir eu ayant étant car mais donc or comme aussi afin même tout toute tous toutes celui celle ceux celles là ci moi toi eux quand lorsque puis alors ainsi très bien c’est jusque jusqu fois va vers chez entre contre cela ceci voici voilà non oui".split())
TOK=re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*")
def sans(s):return ''.join(x for x in unicodedata.normalize('NFD',s.lower().replace('œ','oe')) if not unicodedata.combining(x))
END=re.compile(r'(issaient|issait|issant|eraient|erait|assent|eront|erons|iront|aient|erent|irent|urent|antes|ances|ement|erez|era|ira|ait|ais|ant|ent|ons|ez|ees|ee|es|er|ir|is|it|us|ut|ie|e|s|x|a|i|u)$')
def stem(w):
    w=sans(w)
    if len(w)<=4:return w.rstrip('sx') if len(w)>3 else w
    r=END.sub('',w);return r if len(r)>=3 else w

def main():
    eng,org=lire();print('mots lus',sum(map(len,eng.values())))
    V=[];alerte=[]
    cnt=lambda D:(lambda r:[r[(k[0],k[1])].append(k[2]) for k in D] and r)(collections.defaultdict(list))
    ce,co=cnt(eng),cnt(org)
    for b in BOOKS:
        for ci,ch in enumerate(DARBY[b],1):
            e,o=max(ce[(b,ci)],default=0),max(co[(b,ci)],default=0);n=len(ch)
            src=org if o==n and e!=n else eng
            if n not in (e,o):alerte.append((b,ci,n,e,o));src=org if abs(o-n)<abs(e-n) else eng
            for vi,t in enumerate(ch,1):V.append((b,ci,vi,t,src.get((b,ci,vi),[]) if not(src is eng and vi==1) else eng.get((b,ci,0),[])+eng.get((b,ci,1),[])))
    print('chapitres au nombre de versets différent :',alerte)
    print('versets sans mots :',sum(1 for v in V if not v[4]),[v[:3] for v in V if not v[4]][:30])
    # ---- alignement
    toks=[[(m.group(),m.start()) for m in TOK.finditer(v[3])] for v in V]
    P=[]
    for v,tk in zip(V,toks):P.append(([stem(w) if sans(w) not in SS else None for w,_ in tk],[s for _,s in v[4]]))
    def ibm(src,dst,it=6):
        t=None
        for k in range(it):
            c=collections.defaultdict(float);tot=collections.defaultdict(float)
            for A,Bb in zip(src,dst):
                A=A+['∅']
                for y in Bb:
                    if t is None:q=[1/len(A)]*len(A)
                    else:
                        q=[t.get((x,y),1e-9) for x in A];z=sum(q);q=[p/z for p in q]
                    for x,p in zip(A,q):
                        if p>1e-4:c[(x,y)]+=p;tot[x]+=p
            t={k2:n/(tot[k2[0]]+1.0) for k2,n in c.items()} # +1 : calme les mots rares
            print(' passe',k+1,len(t));sys.stdout.flush()
        return t
    F=[[x for x in a if x] for a,_ in P];S=[b for _,b in P]
    tfs=ibm(S,F);tsf=ibm(F,S)  # tfs[(s,f)], tsf[(f,s)]
    liens=[];nl=0
    for a,b in P:
        sc={}
        for i,f in enumerate(a):
            if not f:continue
            for j,s in enumerate(b):
                x=tfs.get((s,f),0)*tsf.get((f,s),0)
                if x>0.004:sc[(i,j)]=x*(1-.15*abs(i/len(a)-j/len(b)))
        L={};ui=set()
        for (i,j),x in sorted(sc.items(),key=lambda z:-z[1]):
            if i in ui or j in L:continue
            # le mot français doit préférer nettement ce mot original
            riv=max([y for (i2,j2),y in sc.items() if i2==i and b[j2]!=b[j]],default=0)
            if riv>x*.6:continue
            L[j]=i;ui.add(i)
        liens.append(L);nl+=len(L)
    # un lien doit se répéter (au moins 2 versets) pour être sûr, sauf pour un nom propre
    def racine(v,tk,j,i):return (v[4][j][1],stem(tk[i][0]))
    vu=collections.Counter(p for v,tk,L in zip(V,toks,liens) for p in {racine(v,tk,j,i) for j,i in L.items()})
    for v,tk,L in zip(V,toks,liens):
        for j,i in list(L.items()):
            if vu[racine(v,tk,j,i)]<2 and not (tk[i][0][0].isupper() and tk[i][1]>0):del L[j]
    nl=sum(map(len,liens))
    print('liens',nl,'sur',sum(len([x for x in a if x]) for a,_ in P),'mots pleins de Darby')
    ecrire(V,toks,liens)

POS={'N-M':'nom masculin','N-F':'nom féminin','N-N':'nom neutre','N':'nom','V':'verbe','A':'adjectif','ADV':'adverbe','Adv':'adverbe','PREP':'préposition','Prep':'préposition','CONJ':'conjonction','Conj':'conjonction','INJ':'interjection','Intj':'interjection','PRT':'particule','N-PRI':'nom propre','DemP':'pronom démonstratif','Intg':'interrogatif'}
def lexique():
    R={};rk={}
    for f in('tbesh','tbesg'):
        for l in open(os.path.join(SRC,f+'.txt'),encoding='utf8'):
            c=l.rstrip('\n').split('\t')
            m=re.match(r'([HG])0*(\d+)',c[0])
            if not m or len(c)<7:continue
            k=m[1]+m[2]
            rel=c[1].split('=')[-1].strip() if '=' in c[1] else '' # vide : sens principal ; « a Meaning of », « a Name of »… sinon
            rang=0 if not rel else 1 if 'Meaning' in rel else 2
            if c[5][:1]=='N' and re.search('[ ־]',c[3].strip()):rang+=5 # nom de lieu composé
            if k in R and rk[k]<=rang:continue
            rk[k]=rang;p=c[5].split(':')
            tr=c[4].replace('.','').strip()
            if m[1]=='G':tr=re.sub(r'(^|, )([aeiouyēō]+?)h',r'\1h\2',tr) # esprit rude : « uhios » → « huios »
            R[k]=[c[3].strip(),tr,'nom propre' if p[0]=='N' else POS.get(p[-1].split(' ')[0],''),re.sub(r'\s*[:].*','',c[6]).strip()]
    return R
def ecrire(V,toks,liens):
    for d in('strong','lex','conc'):os.makedirs(os.path.join(DATA,d),exist_ok=True)
    def ec(p,o):
        s=json.dumps(o,ensure_ascii=False,separators=(',',':'));open(os.path.join(DATA,p),'w',encoding='utf8',newline='\n').write(s);return len(s.encode())
    D={b:[] for b in BOOKS};tot=collections.Counter();fr=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));oc=collections.defaultdict(list)
    for n,(v,tk,L) in enumerate(zip(V,toks,liens)):
        b,c,_,_,ws=v
        while len(D[b])<c:D[b].append([])
        D[b][c-1].append('|'.join(f"{w},{s},{L.get(j,'')}" for j,(w,s) in enumerate(ws)))
        for j,(w,s) in enumerate(ws):
            tot[s]+=1
            if not oc[s] or oc[s][-1]!=n:oc[s].append(n)
            if j in L:
                f=tk[L[j]][0];f=f if L[j]>0 and f[0].isupper() else f.lower();fr[s][stem(f)][f]+=1
    z=sum(ec(f'strong/{b}.json',D[b]) for b in BOOKS);print('strong',z)
    X=lexique();out={'H':{},'G':{}};man=[]
    for s in sorted(tot,key=lambda s:(s[0],int(s[1:]))):
        if s not in X:man.append(s)
        g=sorted(((c.most_common(1)[0][0],sum(c.values())) for c in fr[s].values()),key=lambda x:-x[1])
        # même mot avec et sans majuscule déjà réunis par la racine ; les rendus isolés sont écartés s'il y en a de meilleurs
        g=[x for x in g if x[1]>1 or x[0][0].isupper()];som=sum(x[1] for x in g)
        # mots-outils (car, afin que, être, avoir…) : leurs rendus français ne sont pas fiables
        g=[] if som<.2*tot[s] or X.get(s,['']*4)[2] in('conjonction','préposition','particule','pronom démonstratif') else [x for x in g if x[1]>=.03*som][:8]
        out[s[0]][s[1:]]=X.get(s,['','','',''])+[tot[s],g]
    print('absents du lexique',len(man),man[:20])
    for k in out:print('lex',k,len(out[k]),ec(f'lex/{k.lower()}.json',out[k]))
    b36=lambda n:(b36(n//36) if n>35 else '')+'0123456789abcdefghijklmnopqrstuvwxyz'[n%36]
    ch=collections.defaultdict(dict)
    for s,l in oc.items():ch[s[0].lower()+str(int(s[1:])//1000)][s[1:]]='.'.join(b36(x-y) for x,y in zip(l,[0]+l))
    print('conc',sum(ec(f'conc/{k}.json',x) for k,x in ch.items()),sorted(ch))
    ec('conc/v.json',{b:[len(c) for c in DARBY[b]] for b in BOOKS})
SS={sans(x) for x in STOP}
if __name__=='__main__':main()

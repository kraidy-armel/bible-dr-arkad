import os
import json,sqlite3,glob,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vmap import CODES,eng2org
DB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','bible_databases','formats','')
F=json.load(open(DB+'json/FreJND.json'))['books']
K=[b['name'] for b in json.load(open(DB+'json/KJV.json'))['books']]
def norm(n): return n.replace('1 ','I ').replace('2 ','II ').replace('3 ','III ').replace('Revelation','Revelation of John')
NAME2CODE={n:c for n,c in zip(K,CODES)}
NAME2CODE.update({n:c for n,c in zip([b['name'] for b in F],CODES)})
ABR=dict(zip(CODES,"Gn Ex Lv Nb Dt Jos Jg Rt 1S 2S 1R 2R 1Ch 2Ch Esd Né Est Jb Ps Pr Ec Ct És Jr Lm Éz Dn Os Jl Am Ab Jon Mi Na Ha So Ag Za Ml Mt Mc Lc Jn Ac Rm 1Co 2Co Ga Ép Ph Col 1Th 2Th 1Tm 2Tm Tt Phm Hé Jc 1P 2P 1Jn 2Jn 3Jn Jude Ap".split()))
ABR={k:re.sub(r'^(\d)',r'\1 ',v) for k,v in ABR.items()}
TXT={(c,ci+1,v['verse']):v['text'] for c,b in zip(CODES,F) for ci,ch in enumerate(b['chapters']) for v in ch['verses']}
def build(book_eng, code, minvotes=1):
    rows=set()
    for f in sorted(glob.glob(DB+'sqlite/extras/*.db')):
        rows|=set(sqlite3.connect(f).execute("select from_chapter,from_verse,to_book,to_chapter,to_verse_start,to_verse_end,votes from cross_references where from_book=?",(book_eng,)).fetchall())
    refs={}
    for fc,fv,tb,tc,t1,t2,votes in rows:
        if votes<minvotes: continue
        tcode=NAME2CODE[norm(tb)]
        # map source & target (source = eng numbering)
        s=eng2org(code,fc,fv)
        a=eng2org(tcode,tc,t1); b=eng2org(tcode,tc,t2)
        if a[1]!=b[1]: b=a
        vs=[(a[0],a[1],v) for v in range(a[2],b[2]+1)]
        if len(vs)>30: vs=vs[:30]
        vs=[x if x in TXT else (x[0],x[1],max(v for (cc,ch,v) in TXT if cc==x[0] and ch==x[1])) for x in vs]
        texts=[TXT.get(x) for x in vs]
        if None in texts: continue
        lab=f"{ABR[tcode]} {a[1]}:{a[2]}"+(f"-{b[2]}" if b[2]>a[2] else "")
        item=[lab,tcode,a[1],a[2],b[2],votes,[ [x[2],t] for x,t in zip(vs,texts)]]
        refs.setdefault(f"{s[1]}:{s[2]}",[]).append(item)
    for k in refs:
        refs[k].sort(key=lambda r:-r[5])
        seen=set(); out=[]
        for r in refs[k]:
            if r[0] in seen: continue
            seen.add(r[0]); out.append(r)
        refs[k]=out
    bi=CODES.index(code)
    chapters=[[[v['verse'],v['text']] for v in ch['verses']] for ch in F[bi]['chapters']]
    return chapters,refs
if __name__=='__main__':
    ch,refs=build('Ephesians','EPH')
    n=sum(len(c) for c in ch); empty=[f"{ci+1}:{v[0]}" for ci,c in enumerate(ch) for v in c if f"{ci+1}:{v[0]}" not in refs]
    print('verses',n,'with refs',len(refs),'empty',empty)
    import statistics; print('median refs',statistics.median(len(v) for v in refs.values()), max(len(v) for v in refs.values()))
    print([r[0] for r in refs['4:8']], [r[0] for r in refs['4:9']][:8],[r[0] for r in refs['4:10']][:8])
    json.dump({'chapters':ch,'refs':refs},open('eph.json','w'),ensure_ascii=False)
    import os; print(os.path.getsize('eph.json'))

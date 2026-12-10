import json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build_data import build,CODES,ABR,TXT
TOPN=10
def group(items):
    vs={}
    for r in items:
        for n,t in r[6]: vs[(r[1],r[2],n)]=t
    keys=sorted(vs,key=lambda k:(CODES.index(k[0]),k[1],k[2]))
    groups=[]
    for k in keys:
        if groups and groups[-1]['b']==k[0] and groups[-1]['c']==k[1]: groups[-1]['v'].append(k[2])
        else: groups.append({'b':k[0],'c':k[1],'v':[k[2]]})
    out=[]
    for g in groups:
        runs=[]
        for v in g['v']:
            if runs and v==runs[-1][1]+1: runs[-1][1]=v
            else: runs.append([v,v])
        lab=f"{ABR[g['b']]} {g['c']}:"+", ".join(f"{a}-{b}" if b>a else f"{a}" for a,b in runs)
        out.append([lab,g['b'],g['c'],g['v'][0],[[v,vs[(g['b'],g['c'],v)]] for v in g['v']]])
    return out
ch,refs=build('Ephesians','EPH')
R={}
for k,items in refs.items():
    top=group(items[:TOPN]); allg=group(items)
    R[k]={'t':top,'a':allg if len(allg)>len(top) else None}
json.dump({'chapters':ch,'refs':R},open('site/eph.json','w'),ensure_ascii=False)
print([g[0] for g in R['4:11']['t']]); print([g[0] for g in R['4:11']['a']]); print([g[0] for g in R['1:3']['t']])
import os; print(os.path.getsize('site/eph.json'))

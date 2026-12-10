import os
import json,re
SM=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','versification-specification','versification-mappings','standard-mappings','')
CODES="GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()
E=json.load(open(SM+'eng.json'))
def parse(s):
    m=re.match(r'(\w+) (\d+):(\d+)(?:-(\d+))?$',s); b,c,v1,v2=m.groups(); v1=int(v1); return b,int(c),v1,int(v2) if v2 else v1
M={}
for a,b in E['mappedVerses'].items():
    try: ab,ac,a1,a2=parse(a); bb,bc,b1,b2=parse(b)
    except AttributeError: continue
    for i in range(a2-a1+1):
        M[(ab,ac,a1+i)]=(bb,bc,min(b1+i,b2))
def eng2org(code,c,v):
    return M.get((code,c,v),(code,c,v))

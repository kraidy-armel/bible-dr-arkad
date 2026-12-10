import os
import re,glob,json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources','lsg','p.sfm','')
def clean(t):
    t=re.sub(r'\\f .*?\\f\*','',t); t=re.sub(r'\\x .*?\\x\*','',t)
    t=re.sub(r'\\(it|bd|em)\*?',' ',t); t=re.sub(r'\\[a-z0-9]+\*?\s?','',t)
    return re.sub(r'\s+',' ',t).strip()
def intro(code):
    f=[x for x in glob.glob(D+'*.sfm') if re.search(r'-\d\d-'+code+r'\.p\.sfm$',x)][0]
    out={'keys':'','paras':[],'plan':[]}
    for line in open(f,encoding='utf-8'):
        if line.startswith('\\c '): break
        m=re.match(r'\\(\w+)\s?(.*)',line.strip())
        if not m: continue
        tag,rest=m.groups()
        if tag=='imt3': out['keys']=clean(rest).strip('() ')
        elif tag in('ip','ipi','im','ipq','iq','iq1','iq2','ili','ili1'):
            t=clean(rest)
            if t: out['paras'].append(['li' if tag in('ipi','ili','ili1') else 'p',t])
        elif tag in('io1','io2','io'):
            mm=re.match(r'(.*?)\\ior (.*?)\\ior\*',rest)
            if mm: out['plan'].append([clean(mm.group(1)),mm.group(2).strip(),1 if tag!='io2' else 2])
            else: out['plan'].append([clean(rest),'',1 if tag!='io2' else 2])
    return out
if __name__=='__main__':
    for c in ['GEN','PSA','MAT','OBA','REV']:
        i=intro(c); print(c,i['keys'],len(i['paras']),i['plan'][:3])

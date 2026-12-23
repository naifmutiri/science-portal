#!/usr/bin/env python3
"""فحص حزم الدروس: البنية، والطول، والتوازن، والتشكيل، والتكرار."""
import sys,re,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=[sys.argv[0],'.']+sys.argv[1:]
import importlib.util; spec=importlib.util.spec_from_file_location('b',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build.py')); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
P=b.parse_packs(); W=[]; seen={}
def T(t): return b.strip(t)
HAR=re.compile('[\u064B-\u0652]'); LET=re.compile('[\u0621-\u064A]')
def ratio(t): 
    l=len(LET.findall(t)); return len(HAR.findall(t))/l if l else 1
lv={'k':0,'a':0,'r':0}; longest=0; nq=0; rightlong=0
for c in b.CAT:
    p=P.get(c['id']); w=c['id']
    if not p: continue
    for k in('mis','fix','up','home'):
        if k not in p: W.append(f'{w}: ينقص {k}')
    if len(p['out'])!=3: W.append(f'{w}: النواتج {len(p["out"])}')
    if [x[0] for x in p['out']]!=['k','a','r']: W.append(f'{w}: مستويات النواتج {[x[0] for x in p["out"]]}')
    need=3 if c['g']<=2 else 4
    if len(p['q'])<need: W.append(f'{w}: الأسئلة {len(p["q"])}')
    n=3 if c['g']<=2 else 4
    for q in p['q']:
        nq+=1; lv[q['l']]+=1
        if len(q['op'])!=n: W.append(f'{w}: خيارات {len(q["op"])}: {q["q"][:40]}')
        if q['r'] is None: W.append(f'{w}: بلا إجابة: {q["q"][:40]}')
        if len(set(map(T,q['op'])))!=len(q['op']): W.append(f'{w}: خيار مكرر: {q["q"][:40]}')
        if not q['w']: W.append(f'{w}: بلا تفسير: {q["q"][:40]}')
        if not 1<=q['o']<=3: W.append(f'{w}: ناتج {q["o"]}')
        s=T(q['q']); 
        if s in seen: W.append(f'{w}: سؤال مكرر مع {seen[s]}')
        seen[s]=w
        L=[len(T(o)) for o in q['op']]; r=L[q['r']]; o=[x for i,x in enumerate(L) if i!=q['r']]
        if r==max(L) and r>1.6*(sum(o)/len(o)) and r-max(o)>8: rightlong+=1; W.append(f'{w}: الصحيح أطول بوضوح ({r}/{max(o)}): {q["q"][:50]}')
        if len(T(q['q']))>(130 if c['g']<=2 else 260): W.append(f'{w}: سؤال طويل {len(T(q["q"]))}: {q["q"][:50]}')
        if q['fig'] and q['fig'][0]=='T':
            rows=[r.split('|') for r in q['fig'][1].split('//')]
            if len({len(r) for r in rows})!=1: W.append(f'{w}: جدول غير منتظم: {q["fig"][1][:60]}')
        if re.search('[0-9]',re.sub(r'\{.*?\}','',q['q'])+''.join(q['op'])+q['w']): W.append(f'{w}: أرقام غربية: {q["q"][:50]}')
    if not any(q['l']=='r' for q in p['q']): W.append(f'{w}: بلا سؤال استدلال')
    if {q['o'] for q in p['q']}-{1,2,3}: W.append(f'{w}: ربط خاطئ')
    if not {2,3}<= {q['o'] for q in p['q']}: W.append(f'{w}: الناتجان ٢ و٣ غير مقيسين معًا: {sorted({q["o"] for q in p["q"]})}')
    if c['g']<=2 or (c['g']==3 and c['t']==1):
        for t in [x[1] for x in p['out']]+p.get('mis',[])+[p.get('fix','')]+p.get('up',[])+sum([[q['q'],q['w']]+q['op'] for q in p['q']],[]):
            for word in re.findall('[\u0621-\u0652]+',t):
                pl=re.sub('[\u064B-\u0652]','',word)
                if len(pl)>=3 and ratio(word)<0.45 and pl not in('في','من','على','إلى','ما','لا','هذا','ذلك'): W.append(f'{w}: تشكيل ناقص «{word}» في: {t[:40]}')
    if re.search('[a-z]{3,}|[A-Z]{3,}',''.join(p.get('mis',[])+p.get('up',[])+p.get('home',[])+[p.get('fix','')]+[x[1] for x in p['out']]+sum([[q['q'],q['w']]+q['op'] for q in p['q']],[]))): W.append(f'{w}: حروف لاتينية')
print('حزم',len(P),'أسئلة',nq,lv,'| الصحيح أطول',rightlong); print('\n'.join(W) or 'لا ملاحظات')

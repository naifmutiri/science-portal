#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يكتب split.txt من نتيجة فحص شاشة العرض: python3 mk_split.py audit_far.json <جذر الموقع الذي فُحص> [الحد]"""
import sys,os,re,json
A=sys.argv[1:]; sys.argv=['x','/tmp/none']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build as B, crowd as C
lim=float(A[2]) if len(A)>2 else 1.45; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'split.txt'); old=[l for l in open(f,encoding='utf-8')] if os.path.exists(f) else []; L=[l for l in old if l.strip() and l[0]!='#']; have={l.split()[1] for l in L}; n=0
for x in json.load(open(A[0])):
    c=B.BY[x['id']]
    if not c['n']: continue
    S=re.findall(r'(?s)<section class="slide.*?</section>',open(os.path.join(A[1],c['href']),encoding='utf-8').read()); F={}
    for i,r,a in x['res']: F.setdefault(i,r['f'])
    for i,v in F.items():
        s=S[i-1]
        if not v or v>lim or re.search(r'science-plus|data-(lx|bk)=|class="slide cover',s[:400]): continue
        b=s.find('<div class="body">'); h=s[b+18:s.rfind('</div></section>')] if b>0 else ''
        if not h or re.search(r'<(svg|img|input|select|canvas|script)\b|\bid="|<button(?! class="ansBtn")',h): continue
        A_=C.atoms(h)
        if not A_ or len(A_)<2 or all('class="qa"' in a[2][:20] for a in A_) or re.search('(أهداف التعلم|الأهداف)<',C.HAR.sub('',s[:400])): continue
        k=C.key(s)
        if k not in have: L.append(f"{c['id']} {k} # {C.bare(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',s).group(1))[:60]}\n"); have.add(k); n+=1
open(f,'w',encoding='utf-8').write('# شرائح نصية ظهرت بخط صغير في فحص شاشة العرض، فيقسمها البناء. يكتبها mk_split.py.\n'+''.join(sorted(L))); print('أضيف',n,'المجموع',len(L))

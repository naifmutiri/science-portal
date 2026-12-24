#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الشرائح المزدحمة: شريحة تجمع الأدوات والخطوات تصير شريحة للأدوات، ثم شريحة أو أكثر للخطوات، بخط يُقرأ من آخر الصف."""
import re,math,os,hashlib
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'); ar=lambda n:str(n).translate(AR)
HAR=re.compile('[\u064b-\u0652\u0670\u0640]'); bare=lambda t:re.sub(r'\s+',' ',HAR.sub('',re.sub(r'<[^>]+>',' ',t))).strip()
LIMIT=300   # أكثر عدد من الحروف في شريحة خطوات واحدة
def close(x,i):
    """نهاية العنصر <div> الذي يبدأ عند i."""
    d=0
    for t in re.finditer(r'<div\b|</div>',x[i:]):
        d+=1 if t.group(0)!='</div>' else -1
        if d==0: return i+t.end()
    raise ValueError('وسم غير مغلق')
def chunks(L,n):
    """يقسم القائمة إلى n أجزاء متتابعة متقاربة الطول."""
    W=[len(bare(x))+35 for x in L]; out=[]; rest=sum(W); k=0
    for p in range(n,0,-1):
        goal=rest/p; acc=0; j=k
        while j<len(L)-(p-1) and (j==k or abs(acc+W[j]-goal)<=abs(acc-goal)): acc+=W[j]; j+=1
        if p==1: j=len(L); acc=sum(W[k:])
        out.append((k,L[k:j])); rest-=acc; k=j
    return [c for c in out if c[1]]
def rng(a,b): return f'الخطوة {ar(a)}' if a==b else f'الخطوتان {ar(a)} و{ar(b)}' if b==a+1 else f'الخطوات {ar(a)} – {ar(b)}'
def cols(L):
    """بطاقات الأدوات: عمودان للقليل أو الطويل، وثلاثة لغير ذلك."""
    w=max([len(bare(l)) for l in L] or [0]); return ' c2' if w>30 or len(L) in(2,4) or (len(L)==3 and w>20) else ''
def split_steps(x):
    m=re.search(r'<div style="display:flex;[^"]*align-items:flex-start[^"]*">',x); b=x.find('<div class="body">')
    if not m or b<0 or 'class="list num"' not in x: return [x]
    end=close(x,m.start()); inner=x[m.end():end-6]; ch=[]; i=0
    while True:
        k=inner.find('<div',i)
        if k<0: break
        e=close(inner,k); ch.append(inner[k:e]); i=e
    if len(ch)!=2 or not all(c.count('<ul class="list')==1 for c in ch): return [x]
    mat=next((c for c in ch if 'class="list num"' not in c),None); st=next((c for c in ch if 'class="list num"' in c),None)
    if not mat or not st or not re.search('أحتاج إلى|الأدوات|المواد',bare(mat)): return [x]
    if len(bare(x))<330: return [x]
    lis=lambda c:re.findall(r'(?s)<li[^>]*>.*?</li>',c); M=[re.sub(r'^<li[^>]*>','<li>',l) for l in lis(mat)]; S=[re.sub(r'^<li[^>]*>','<li>',l) for l in lis(st)]
    before=lambda c:c[c.index('>')+1:c.index('<ul class="list')]; hm=bare(before(mat)).rstrip(':： '); hs=bare(before(st)).rstrip(':： ')
    raw=re.sub(r'<[^>]+>','',before(st)).strip().rstrip(':： ')
    head=x[:b+len('<div class="body">')]; pre=x[b+len('<div class="body">'):m.start()]; tail='</div></section>'; k=x.rindex(tail); post=x[end:k]; rest=x[k+len(tail):]
    pre=re.sub(r'(<div class="box [^"]*") style="font-size:\d+px;?"',r'\1',pre)
    out=[head+pre+f'<div class="lxNeed"><h3>{hm}</h3><ul class="list lxMat{cols(M)}">{"".join(M)}</ul></div>'+tail+'\n']
    n=max(1,math.ceil(sum(len(bare(l)) for l in S)/LIMIT)); n=min(n,len(S)); C=chunks(S,n); T=lambda c:sum(len(bare(l)) for l in c[1])
    if len(C)>1 and T(C[-1])<120 and T(C[-2])+T(C[-1])<430: C[-2:]=[(C[-2][0],C[-2][1]+C[-1][1])]
    for j,(a,L) in enumerate(C):
        t=rng(a+1,a+len(L)); t=t if not hs or 'خطوات' in hs else f'{raw}: {t}'
        h=re.sub(r'(?s)(<h2[^>]*>).*?(</h2>)',lambda q:q.group(1)+t+q.group(2),head,count=1)
        out.append(h+f'<ul class="list num"{f" style=%scounter-reset:n {a}%s"%(chr(34),chr(34)) if a else ""}>{"".join(L)}</ul>'+(post if j==len(C)-1 else '')+tail+'\n')
    out[-1]=out[-1].rstrip('\n')+rest
    return out

# ---------------------------------------------------------------- شرائح النص الطويلة: تنقسم إلى شريحتين متوازنتين بدل خط صغير
W=1400; F=54; CH=.325           # عرض المتن، وحجم الخط عند ×١٫٦، ومتوسط عرض الحرف
_n=lambda t,w=W,f=F:max(1,math.ceil(len(bare(t))*f*CH/w))
def kids(h):
    """أبناء المتن من المستوى الأول: [(الوسم، الصنف، النص)]، أو None إن وُجد نص خارج العناصر."""
    out=[]; i=0
    while True:
        m=re.compile(r'\s*<(div|p|ul|ol|table|h[1-6])\b([^>]*)>').match(h,i)
        if not m: return out if not h[i:].strip() else None
        t=m.group(1); d=0; e=None
        for q in re.finditer(r'<'+t+r'\b|</'+t+'>',h[m.start():]):
            d+=1 if q.group(0)[1]!='/' else -1
            if d==0: e=m.start()+q.end(); break
        if e is None: return None
        c=re.search(r'class="([^"]*)"',m.group(2)); out.append((t,(c.group(1) if c else '').split(),h[m.start():e].strip())); i=e
def row_h(r,m):
    C=re.findall(r'(?s)<t[dh][^>]*>(.*?)</t[dh]>',r); L=[len(bare(c)) for c in C]; s=sum(max(x,6)**.5 for x in L) or 1
    return max([_n(c,max(150,1330*max(len(bare(c)),6)**.5/s-36),48) for c in C] or [1])*68+28
def atoms(h):
    """وحدات لا تنقسم: [ارتفاع، غلاف، نص، يلتصق بما قبله، يلتصق بما بعده]"""
    K=kids(h); A=[]
    if K is None: return None
    for j,(t,c,x) in enumerate(K):
        x=re.sub(r'(<ul class="list[^"]*") style="font-size:\d+px;?"',r'\1',x)
        if t=='ul' and 'list' in c:
            o=x[:x.index('>')+1]
            for k,l in enumerate(re.findall(r'(?s)<li[^>]*>.*?</li>',x)): A.append([_n(l,1270)*84+42,('ul',j,o,k),l,0,0])
        elif t=='table' and len(re.findall('<tr',x))>3 and '<th' in x:
            R=re.findall(r'(?s)<tr[^>]*>.*?</tr>',x); o=x[:x.index('<tr')]+R[0]; hd=row_h(R[0],0)
            for k,r in enumerate(R[1:]): A.append([row_h(r,0)+(hd if k==0 else 0),('table',j,o,k),r,0,0])
        elif t=='div' and c[:1]==['cards'] and x.count('<div class="card')>5:
            D=[]; i=x.index('>')+1; o=x[:i]
            for y in kids(x[i:-6]) or []: D.append(y[2])
            if len(D)<6: return None
            q,w=(4,285) if len(D) in(7,8) else (3,390)
            for k,d in enumerate(D): A.append([(_n(d,w,46)*76+125)/q+6,('cards',j,o,k),d,0,0])
        elif t=='div' and not c and re.match(r'<div style="display:flex;[^"]*">',x):
            i=x.index('>')+1; D=kids(x[i:-6])
            if not D or len(D)!=2: return None
            for k,d in enumerate(D):   # عمودان: يُقرأ الأول ثم الثاني
                y=d[2]; n=atoms(y[y.index('>')+1:-6])
                if n is None: return None
                for a in n:
                    if a[1]: a[1]=(a[1][0],(j,k,a[1][1]))+a[1][2:]
                A+=n
        elif 'qa' in c:
            q=re.search(r'(?s)<p class="q"[^>]*>(.*?)</p>',x); A.append([_n(q.group(1) if q else '',1330)*84+190+_n(re.sub(r'(?s)<p class="q".*?</p>','',x),1270)*80,None,x,0,0])
        elif t[0]=='h': A.append([104,None,x,0,1])
        elif c[:1]==['map']: A.append([640,None,x,0,0])
        elif 'box' in c: s=len(bare(x)); A.append([_n(x,1330)*90+62,None,x,int(s<95 and not c.count('ask')),0])
        elif t=='p' or 'muted' in c: s=bare(x); A.append([_n(x)*90+14,None,x,int('muted' in c),int(len(s)<70 or s.endswith((':','؟')))])
        else: return None
    if len(A)>1 and A[-1][1] is None and len(bare(A[-1][2]))<110 and 'class="qa"' not in A[-1][2]: A[-1][3]=1   # حاشية قصيرة لا تنفرد بشريحة
    return A
def render(P):
    out='';i=0
    while i<len(P):
        w=P[i][1]
        if not w: out+=P[i][2]; i+=1; continue
        j=i
        while j<len(P) and P[j][1] and P[j][1][:2]==w[:2]: j+=1
        kind,_,o,k=w
        if kind=='ul' and k and 'class="list num"' in o:
            z=re.search(r'counter-reset:n (\d+)',o); o='<ul class="list num" style="counter-reset:n %d">'%(k+int(z.group(1) if z else 0))
        body=''.join(a[2] for a in P[i:j]); out+=o+body+{'ul':'</ul>','table':'</table>','cards':'</div>'}[kind]; i=j
    return out
TALL=1060   # بهذا الحد تنقسم الشرائح التي كان نصها عند ×١٫٣٠ أو أقل غالبًا
def key(x):
    """بصمة نص المتن، تُعرف بها الشريحة مهما تغيّر رقمها."""
    b=x.find('<div class="body">'); return hashlib.md5(re.sub(r'\W','',bare(x[b+18:x.rfind('</div></section>')])).encode()).hexdigest()[:10]
def small():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'split.txt')
    return {l.split()[1] for l in open(f,encoding='utf-8') if l.strip() and l[0]!='#'} if os.path.exists(f) else set()
SMALL=small()   # شرائح ظهر نصها دون ×١٫٥ في فحص شاشة العرض، فتنقسم وإن لم تبلغ الحد
def split_dense(x,log=None):
    b=x.find('<div class="body">'); e=x.rfind('</div></section>')
    if b<0 or e<0 or re.search(r'data-(lx|bk)=|science-plus|class="slide cover',x[:400]): return [x]
    b+=len('<div class="body">'); h=x[b:e]
    if re.search(r'<(svg|img|input|select|canvas|script)\b|\bid="|<button(?! class="ansBtn")',h): return [x]
    A=atoms(h)
    if not A or len(A)<2: return [x]
    isq=lambda a:a[1] is None and 'class="qa"' in a[2][:20]
    if isq(A[0]) and all(isq(a) or (a[1] is None and '<div class="box' in a[2][:20]) for a in A): return [x]   # الأسئلة وحدها يعرضها العارض سؤالًا سؤالًا
    if re.search('(أهداف التعلم|الأهداف)<',HAR.sub('',x[:400])): return [x]
    tot=sum(a[0]+14 for a in A)
    if log is not None: log.append(tot)
    if tot<TALL and not(tot>560 and key(x) in SMALL): return [x]
    best=None
    for j in range(1,len(A)):
        if A[j][3] or A[j-1][4]: continue
        l=sum(a[0]+14 for a in A[:j]); w=max(l,tot-l)
        if A[j][1] and A[j-1][1] and A[j][1][:2]==A[j-1][1][:2]:
            n=sum(1 for a in A if a[1] and a[1][:2]==A[j][1][:2]); k=A[j][1][3]; w+=0 if min(k,n-k)>1 else 160
            if A[j][1][0]=='cards' and k%3: w+=90
        if best is None or w<best[0]: best=(w,j)
    if best is None or best[0]>tot-150: return [x]
    j=best[1]; P,Q=A[:j],A[j:]
    warn=[a for a in Q if a[1] is None and 'box safe' in a[2][:30]]       # تنبيه السلامة يُقرأ قبل البدء
    if warn and any(a[1] and a[1][0]=='ul' for a in P): Q=[a for a in Q if a not in warn]; P=P+warn
    H=x[:b]; T=re.sub(r'(?s)(<h2[^>]*>)(.*?)(</h2>)',lambda m:m.group(1)+(m.group(2) if 'تابع' in m.group(2) else m.group(2)+' — تابع')+m.group(3),H,count=1)
    return split_dense(H+render(P)+'</div></section>\n')+split_dense(T+render(Q)+x[e:]) if Q else [x]
def card_cols(x):
    """بطاقات المفردات الكثيرة كانت في صف واحد ضيق: ثلاثة أعمدة أو أربعة، والصف الأخير في الوسط."""
    out='';i=0
    for m in re.finditer(r'<div class="cards"([^>]*)>',x):
        e=close(x,m.start()); y=kids(x[m.end():e-6]) or []; n=len(y); L=sum(len(bare(k[2])) for k in y)/max(n,1)
        if n<5 or L<=(38 if n==5 else 26): continue
        out+=x[i:m.start()]+f'<div class="cards {"c4" if n in(7,8) else "c3"}">'; i=m.end()
    return out+x[i:]
def goals_cols(x):
    """سبعة أهداف أو ثمانية كانت في عمود واحد بخط صغير: عمودان يُقرأ أولهما ثم الثاني."""
    if not re.search('(أهداف التعلم|الأهداف)<',HAR.sub('',x[:400])): return x
    def f(m):
        n=len(re.findall('<li',m.group(0))); return m.group(0) if n<6 else re.sub(r'<ul class="list([^"]*)"(?: style="([^"]*)")?',lambda q:f'<ul class="list{q.group(1)} g2" style="{(q.group(2) or "").rstrip(";")+";" if q.group(2) else ""}--r:{(n+1)//2}"',m.group(0),count=1)
    return re.sub(r'(?s)<ul class="list[^>]*>.*?</ul>',f,x,count=1)
def merge_orphans(S):
    """شريحة «تابع» ليس فيها إلا سطر قصير تعود إلى الشريحة التي قبلها إن اتسعت لها."""
    ti=lambda z:(lambda m:bare(m.group(1)) if m else '')(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',z)); root=lambda t:re.sub(r'\s*— تابع.*','',t); out=[]
    for y in S:
        x=out[-1] if out else ''
        if x and 'تابع' in ti(y) and root(ti(y))==root(ti(x)) and '</div></section>' in x and not re.search(r'science-plus|data-(lx|bk)=',x[:300]+y[:300]):
            parts=[(z,z.find('<div class="body">')+18,z.rfind('</div></section>')) for z in(x,y)]
            if all(b>17 and e>b for _,b,e in parts):
                H=[z[b:e] for z,b,e in parts]; A=[atoms(h) if not re.search(r'<(svg|img|input|select|canvas)\b|\bid="|class="quiz',h) else None for h in H]; T=[sum(a[0]+14 for a in q) if q else None for q in A]
                if T[1] and T[1]<=210 and 'class="qa"' not in H[1] and ((T[0] and T[0]+T[1]<=1040) or 'مهارة القراءة في هذا الدرس' in bare(H[1])):
                    z,b,e=parts[0]; out[-1]=z[:e]+H[1].strip()+z[e:]; continue
        out.append(y)
    return out
def flat(K):
    """عمودا «أحتاج إلى» و«الخطوات» المتجاوران يصيران متتابعين."""
    out=[]
    for k in K:
        if k[0]=='div' and not k[1] and 'display:flex' in k[2][:60]:
            D=kids(k[2][k[2].index('>')+1:-6]) or []; I=[kids(d[2][d[2].index('>')+1:-6]) if d[0]=='div' else None for d in D]
            if len(I)==2 and all(I) and all(sum(q[0]=='ul' for q in i)==1 for i in I) and re.match('أحتاج إلى|الأدوات|المواد',bare(I[0][0][2])) and I[0][0][0][0]=='h' and 'num' in next(q for q in I[1] if q[0]=='ul')[1]: out+=I[0]+I[1]; continue
        out.append(k)
    return out
def join_refs(S):
    """جدول «السؤال | المرجع» في نموذج الاختبار كان موزعًا على شريحتين إلى أربع: جدول واحد في شريحة، والأرقام تنزل في العمود."""
    ti=lambda z:(lambda m:bare(m.group(1)) if m else '')(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',z)); root=lambda t:re.sub(r'\s*— تابع.*','',t); out=[]; cur=None
    def cells(x):
        b=x.find('<div class="body">'); K=kids(x[b+18:x.rfind('</div></section>')]) if b>=0 else None
        if not K or len(K)!=1 or K[0][0]!='table': return None
        R=[[re.sub(r'(?s)^<t[dh][^>]*>|</t[dh]>$','',c).strip() for c in re.findall(r'(?s)<t[dh][^>]*>.*?</t[dh]>',r)] for r in re.findall(r'(?s)<tr[^>]*>.*?</tr>',K[0][2])]
        if not R or not re.match('السؤال المرجع',' '.join(bare(c) for c in R[0])): return None
        return [(r[j],r[j+1]) for j in range(0,len(R[0]),2) for r in R[1:] if len(r)>j+1 and bare(r[j])]
    def flush():
        nonlocal cur
        if cur:
            x,L=cur; num=lambda c:int((re.findall('[٠-٩]+',bare(c[0])) or ['٩٩'])[0].translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))); L=sorted(L,key=num); k=1 if len(L)<5 else 2 if len(L)<9 else 3 if len(L)<13 else 4; n=math.ceil(len(L)/k); b=x.find('<div class="body">')+18
            t='<table class="cmp"><tr>'+'<th>السؤال</th><th>المرجع (ص)</th>'*k+'</tr>'+''.join('<tr>'+''.join('<td>%s</td><td>%s</td>'%(L[j*n+i] if j*n+i<len(L) else ('','')) for j in range(k))+'</tr>' for i in range(n))+'</table>'
            out.append(re.sub(r'(?s)(<h2[^>]*>).*?(</h2>)',r'\1أين أجد الإجابة في الكتاب؟\2',x[:b],count=1)+t+x[x.rfind('</div></section>'):]); cur=None
    for x in S:
        L=cells(x) if 'المرجع' in x else None
        if L is None: flush(); out.append(x)
        elif cur and root(ti(x))==root(ti(cur[0])): cur=(cur[0],cur[1]+L)
        else: flush(); cur=(x,L)
    flush(); return out
def explore_layout(S):
    """في الأصل يقع عنوان «أحتاج إلى» أو «الخطوات» في آخر الشريحة وقائمته في التي تليها، وتنقسم الأدوات على شريحتين. هنا: التوقع، ثم الأدوات كلها في بطاقات، ثم الخطوات تحت عنوانها."""
    ti=lambda z:(lambda m:bare(m.group(1)) if m else '')(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',z)); root=lambda t:re.sub(r'\s*— تابع.*','',t); P=[]
    for x in S:
        b=x.find('<div class="body">'); e=x.rfind('</div></section>'); ok=b>=0 and e>b and not re.search(r'science-plus|data-(lx|bk)=|class="slide cover',x[:400])
        K=kids(x[b+18:e]) if ok else None; P.append([x,b+18,e,flat(K) if K and len(split_steps(x))==1 else K,root(ti(x)),0])
    H=lambda k:k[0][0]=='h'; UL=lambda k:k[0]=='ul' and 'list' in k[1] and 'num' not in k[1]; NEED=lambda k:H(k) and re.match('أحتاج إلى|الأدوات|المواد',bare(k[2])); near=lambda i:i+1<len(P) and P[i][3] is not None and P[i+1][3] is not None and P[i][4]==P[i+1][4]
    for i in range(len(P)):
        if near(i) and P[i][3] and H(P[i][3][-1]): P[i+1][3].insert(0,P[i][3].pop()); P[i][5]=P[i+1][5]=1
    for i in range(len(P)):
        if near(i) and len(P[i][3])>1 and UL(P[i][3][-1]) and NEED(P[i][3][-2]) and P[i+1][3] and UL(P[i+1][3][0]):
            u=P[i][3].pop(); h=P[i][3].pop(); v=P[i+1][3][0]; j=u[2].rindex('</ul>'); P[i+1][3][0]=(u[0],u[1],u[2][:j]+v[2][v[2].index('>')+1:]); P[i+1][3].insert(0,h); P[i][5]=P[i+1][5]=1
    WARN=lambda k:k[1][:1]==['box'] and ('warn' in k[1] or 'safe' in k[1]) and bare(k[2]).startswith('أحذر') and len(bare(k[2]))<150
    for i in range(len(P)):   # تنبيه السلامة يُقرأ مع الأدوات، قبل البدء
        K=P[i][3]; q=next((j for j in range(len(K)-1) if NEED(K[j]) and UL(K[j+1])),None) if K else None
        if q is None: continue
        W_=[]
        for j in range(i,len(P)):
            if P[j][3] is None or P[j][4]!=P[i][4]: break
            for k in [k for k in P[j][3] if WARN(k)]: P[j][3].remove(k); W_.append((k[0],['box','safe'],re.sub(r'^<div class="box [^>]*>','<div class="box safe">',k[2]))); P[j][5]=P[i][5]=1
        P[i][3][q+2:q+2]=W_
    out=[]; gone=None
    def cards(K):
        R=[];j=0
        while j<len(K):
            if j+1<len(K) and NEED(K[j]) and UL(K[j+1]):
                L=re.findall(r'(?s)<li[^>]*>.*?</li>',K[j+1][2]); t=re.sub(r'\s*[:：]\s*$','',re.sub(r'<[^>]+>','',K[j][2]).strip())
                R.append(('div',['lxNeed'],f'<div class="lxNeed"><h3>{t}</h3><ul class="list lxMat{cols(L)}">{"".join(L)}</ul></div>')); j+=2
            else: R.append(K[j]); j+=1
        return R
    for x,b,e,K,r,hit in P:
        if K is not None and any(NEED(K[j]) and UL(K[j+1]) for j in range(len(K)-1)): K=cards(K); hit=1
        if not hit: gone=None; out.append(x); continue
        if not K: gone=r if 'تابع' not in ti(x) else gone; continue
        parts=[K]; q=next((j for j,k in enumerate(K) if k[1]==['lxNeed']),None)
        if q is not None:   # التوقع الطويل في شريحة، والأدوات في شريحة، والخطوات بعدها
            nm=K[q][2].count('<li'); mh=math.ceil(nm/(2 if ' c2"' in K[q][2] else 3))*96+110; pre=sum(_n(k[2],1330)*90+62 for k in K[:q]); post=K[q+1:]; parts=[]
            if q and pre+mh>560: parts.append(K[:q]); cur=[K[q]]
            else: cur=K[:q+1]
            while post and WARN(post[0]): cur=cur+[post.pop(0)]
            if any(k[0] in('ul','ol') for k in post): parts+=[cur,post]
            else: parts.append(cur+post)
        for n,k in enumerate(parts):
            y=x[:b]+''.join(h for _,_,h in k)+x[e:]
            if n and 'تابع' not in ti(y): y=re.sub(r'(?s)(<h2[^>]*>)(.*?)(</h2>)',r'\1\2 — تابع\3',y,count=1)
            if not n and gone==r and 'تابع' in ti(y): y=re.sub(r'\s*—\s*تابع\s*</h2>','</h2>',y,count=1)
            out.append(y)
        gone=None
    return out
STUB=re.compile(r'^(?:الإجابة|الاجابة|الإجابات|إجابة|مثال مقترح|إجابة مقترحة|إجابة نموذجية(?: مقترحة)?(?: لهذا [^؟]{0,20})?|إجابة سؤال «[^»]*»)\s*:?$')
ASK=[   # (الدرس، كلمات من الإجابة، السؤال)
 ('1209','ثقيلان يحتاجان','مَا الَّذِي يَجْعَلُ تَحْرِيكَ بَعْضِ الْأَشْيَاءِ صَعْبًا، وَتَحْرِيكَ بَعْضِهَا سَهْلًا؟'),
 ('2203','الجزء المعتم من الأرض','مَا الْجُزْءُ الْمُعْتِمُ مِنَ الْأَرْضِ؟ وَمَا الْجُزْءُ الْمُضِيءُ مِنَ الْقَمَرِ؟'),
 ('2204','نحو ٧ رمضان','مَتَى يَحْدُثُ كُلُّ طَوْرٍ مِنْ أَطْوَارِ الْقَمَرِ؟ أُعْطِي مِثَالًا.'),
 ('3206','ثوب قطني','فيمَ تتشابهُ قطعتانِ منْ ملابسي؟ وفيمَ تختلفانِ؟'),
 ('4204','منتصف الشهر الهجري','ماذا أكتبُ عنْ طورٍ أختارُهُ منْ أطوارِ القمرِ؟'),
 ('4212','المكواة ←','ما شكل الطاقة التي ينتجها كل جهاز من أجهزة منزلي؟'),
 ('6210','يدفع اللاعب اللوح','كيف يساعد الضغط على لوح القفز اللاعبَ على الارتفاع؟ وأي قوانين الحركة تفسّر ذلك؟')]
LINK={'الصحة':'العلوم والصحة','الكتابة':'العلوم والكتابة','الرياضيات':'العلوم والرياضيات'}   # «إجابة سؤال الصحة»: مربع السؤال الذي تعود إليه
def pair_questions(S,log=None,w=''):
    """في الدرس الأصلي يُكتب السؤال في مربع، ثم «الإجابة» وحدها في بطاقة قد تقع في الشريحة التالية. ينتقل السؤال إلى بطاقة إجابته، فلا تظهر إجابة دون سؤالها."""
    ti=lambda z:(lambda m:bare(m.group(1)) if m else '')(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',z)); root=lambda t:re.sub(r'\s*— تابع.*','',t); P=[]
    for x in S:
        b=x.find('<div class="body">'); e=x.rfind('</div></section>')
        ok=b>=0 and e>b and not re.search(r'science-plus|data-(lx|bk)=|class="slide cover',x[:400]); P.append([x,b+18,e,kids(x[b+18:e]) if ok else None])
    pend=None; last=None; touched=set()
    for i,(x,b,e,K) in enumerate(P):
        r=root(ti(x))
        if r!=last: pend=None
        last=r
        if K is None: pend=None; continue
        for j,(t,c,h) in enumerate(K):
            if t=='div' and 'qa' in c:
                q=re.search(r'(?s)<p class="q"[^>]*>(.*?)</p>',h)
                lab=re.match('إجابة .*(الصحة|الكتابة|الرياضيات)$',bare(q.group(1))) if q else None
                if lab:
                    box=next(((i_,j_) for i_ in(i,i-1) if i_>=0 and P[i_][3] and root(ti(P[i_][0]))==r for j_,(t_,c_,h_) in enumerate(P[i_][3]) if 'box' in c_ and LINK[lab.group(1)] in bare(h_)[:40]),None); pend=box
                fix=next((z for i_,k_,z in ASK if q and i_==w and k_ in bare(h)),None)
                if fix: K[j]=(t,c,h[:q.start(1)]+fix+h[q.end(1):]); touched.add(i); pend=None; continue
                if not q or not (lab or STUB.match(bare(q.group(1)))): pend=None; continue
                if not pend:
                    if log is not None: log.append((i,None,bare(h)[:70]))
                    continue
                pi,pj=pend; H=P[pi][3][pj][2]; txt=H[H.index('>')+1:H.rindex('</')].strip(); same=pi==i
                K[j]=(t,c,h[:q.start(1)]+txt+h[q.end(1):]); P[pi][3][pj]=('',[],''); touched|={i,pi}; pend=None
                if log is not None: log.append((i,'هنا' if same else 'من السابقة',bare(txt)[:150]+' ⟵ '+bare(re.sub(r'(?s)^.*?<div class="ans">','',h))[:80]))
            elif '؟' in bare(h) or (t=='div' and 'ask' in c) or (t=='div' and 'box' in c and re.match('نشاط|النشاط|أتواصل|ألاحظ|أصنف|أكتب|أرسم|أقارن|أقيس|أجرب',bare(h))):
                if (t=='div' and 'box' in c and 'safe' not in c or t=='p') and not re.search(r'<(div|ul|ol|table|svg|img|p|button)\b|\bid=',h[h.index('>')+1:]): pend=(i,j)
                else: pend=None
    out=[]; gone=None
    for i,(x,b,e,K) in enumerate(P):
        y=x if i not in touched else x[:b]+''.join(h for _,_,h in K)+x[e:] if any(h for _,_,h in K) else ''
        if not y: gone=root(ti(x)) if 'تابع' not in ti(x) else None; continue
        if gone and root(ti(y))==gone and 'تابع' in ti(y): y=re.sub(r'(?s)(<h2[^>]*>)(.*?)\s*—\s*(?:<[^>]+>)*\s*تابع\s*(</h2>)',r'\1\2\3',y,count=1)
        gone=None; out.append(y)
    return out
def relieve(s,cut,w=''):
    S,a,e=cut(re.sub(r'<span class="src">\s*</span>','',s)); s=re.sub(r'<span class="src">\s*</span>','',s); return s[:a]+''.join(z for x in merge_orphans(pair_questions(explore_layout(join_refs(S)),w=w)) for y in split_steps(x) for z in map(goals_cols,map(card_cols,split_dense(y))))+s[e:]

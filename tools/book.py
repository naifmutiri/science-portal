#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""محتوى الكتاب الذي لم يكن في الدروس: افتتاحيات الفصول، والإثراءات، ومراجعات الفصول، ودرس «أعمل كالعلماء».
يقرأ الحزم من tools/book/*.txt ويحوّلها إلى شرائح. الفحص: python3 tools/book.py --check

صيغة الحزم
  @O درس رقم | السؤال العام | صفحة      افتتاحية فصل:  l سؤال أساسي   v كلمة | كلمة
  @X درس نوع | العنوان | صفحات          إثراء: skill inq read write math job
  @S درس العنوان | صفحة                 تعليمات السلامة
  @R درس رقم | عنوان الفصل | صفحات      مراجعة فصل:  V جملة ____ | جواب   Q س || ج   G س || ج   P عنوان | خطوة ; … | معيار ; …
  @L رقم | العنوان | صفحات              درس كامل:  %١..٤ عنوان الحصة   = الوسم | العنوان | الصفحات
الكتل:  = شريحة   p فقرة   i فكرة   n ملاحظة   s سلامة   l بند   # خطوة (#٤ يبدأ من ٤)   t صف جدول   e رمز وصف | …
        r يكرر الجدول السابق بجانب السؤال التالي   k مصطلح | معنى   q سؤال || جواب   ? اختيار من متعدد (+ صحيح  - خطأ  w تفسير)   m خطوة | خطوة   f رسم   y تجربة رقمية   h واجب"""
import re,os,sys,glob,json,html,math
HERE=os.path.dirname(os.path.abspath(__file__))
TYPE={'skill':('التركيز على المهارات','التَّرْكِيزُ عَلَى الْمَهَارَاتِ'),'inq':('أعمل كالعلماء','أَعْمَلُ كَالْعُلَمَاءِ'),'read':('قراءة علمية','قِرَاءَةٌ عِلْمِيَّةٌ'),
      'write':('كتابة علمية','كِتَابَةٌ عِلْمِيَّةٌ'),'math':('العلوم والرياضيات','الْعُلُومُ وَالرِّيَاضِيَّاتُ'),'job':('مهن مرتبطة مع العلوم','مِهَنٌ مُرْتَبِطَةٌ بِالْعُلُومِ')}
ORD=['','الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر','الحادي عشر','الثاني عشر','الثالث عشر']
W2=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')

def pages(s): return [int(x) for x in re.findall(r'\d+',(s or '').translate(W2))]
def parse(files=None):
    D=dict(O={},X={},S={},R={},L={}); err=[]
    for f in files or sorted(glob.glob(os.path.join(HERE,'book','*.txt'))):
        cur=None; kind=None; sl=None; q=None; ses=None; seen=False
        for ln,raw in enumerate(open(f,encoding='utf-8'),1):
            line=raw.rstrip('\n').strip(); where=f'{os.path.basename(f)}:{ln}'
            if not line: continue
            if line[0]=='#' and not seen: continue
            try:
                if line[0]=='@':
                    seen=True; kind=line[1]; a=[x.strip() for x in line[3:].split('|')]; q=None; sl=None
                    if kind=='O': i,n=a[0].split(); cur=dict(ch=int(n),q=a[1],p=a[2],l=[],v=[]); assert i not in D['O']; D['O'][i]=cur
                    elif kind=='X': i,t=a[0].split(); assert t in TYPE,t; cur=dict(type=t,title=a[1],p=a[2],slides=[]); D['X'].setdefault(i,[]).append(cur)
                    elif kind=='S': i,t=a[0].split(' ',1); cur=dict(title=t,p=a[1],slides=[]); D['S'][i]=cur
                    elif kind=='R': i,n=a[0].split(); cur=dict(ch=int(n),title=a[1],p=a[2],V=[],Q=[],G=None,P=None,quiz=[]); assert i not in D['R']; D['R'][i]=cur
                    elif kind=='L': cur=dict(id=a[0],title=a[1],p=a[2],ses=[]); D['L'][a[0]]=cur
                    else: raise ValueError('نوع غير معروف')
                    continue
                k=line[0]; v=line[1:].strip()
                if k=='%': nm=[x.strip() for x in v[1:].split('|')]; ses=dict(n=int(v[0].translate(W2)),t=nm[0],sh=nm[1] if len(nm)>1 else '',slides=[]); cur['ses'].append(ses); sl=None; continue
                if k=='=':
                    if kind=='L': a=[x.strip() for x in v.split('|')]; a+=['']*(3-len(a)); sl=dict(tag=a[0],h=a[1],p=a[2],b=[]); ses['slides'].append(sl)
                    else: sl=dict(h=v,b=[]); cur['slides'].append(sl)
                    q=None; continue
                if kind=='O': cur['l' if k=='l' else 'v']+=[v] if k=='l' else [x.strip() for x in v.split('|')]; assert k in 'lv'; continue
                if k=='?':
                    m=re.match(r'\?(\d?)\s+(.+)',line); q=dict(q=m.group(2),n=int(m.group(1) or 0),op=[],r=None,w='',fig=None)
                    if kind=='R': cur['quiz'].append(q)
                    else: sl['b'].append(('?',q))
                    continue
                if q is not None and k in '+-w':
                    if k=='w': q['w']=v; q=None
                    else:
                        if k=='+': assert q['r'] is None,'إجابتان صحيحتان'; q['r']=len(q['op'])
                        q['op'].append(v)
                    continue
                if q is not None and k in 'TBL' and line[1]==' ': q['fig']=(k,v); continue
                if kind=='R':
                    if k=='V': a=v.rsplit('|',1); assert '____' in a[0]; cur['V'].append((a[0].strip(),a[1].strip()))
                    elif k in 'QG':
                        a=[x.strip() for x in v.split('||')]; assert len(a)==2
                        if k=='Q': cur['Q'].append(a)
                        else: cur['G']=a
                    elif k=='P': a=[x.strip() for x in v.split('|')]; assert len(a)==3; cur['P']=(a[0],[x.strip() for x in a[1].split(';')],[x.strip() for x in a[2].split(';')])
                    else: raise ValueError('سطر غير معروف في المراجعة')
                    continue
                if k=='#': m=re.match(r'#(\d*)\s+(.+)',line); sl['b'].append(('#',m.group(2),int(m.group(1) or 0))); continue
                if k=='r':   # الجدول السابق نفسه بجانب السؤال الذي يليه
                    sls=(cur['slides'] if kind!='L' else [z for w in cur['ses'] for z in w['slides']]); rows=next([z[1] for z in q_['b'] if z[0]=='t'] for q_ in reversed(sls) if any(z[0]=='t' for z in q_['b'])); sl['b'].append(('r',rows)); continue
                if k in 'pinsaltekmfyh': sl['b'].append((k,v)); continue
                if k=='q': a=[x.strip() for x in v.split('||')]; assert len(a)==2,'سؤال بلا جواب'; sl['b'].append(('q',a)); continue
                raise ValueError('سطر غير معروف')
            except Exception as e: err.append(f'{where}: {e!r}: {line[:80]}')
    if err: raise SystemExit('\n'.join(err))
    return D

# ---------------------------------------------------------------- الكتل
import build as B
from build import ar,esc,strip
def R(t): return B.rich(ar(t))
def T(g,plain,vocal): return vocal if g<=2 else plain
def src(p,g=3):
    n=pages(p)
    if not n: return ''
    return ar(f'ص {n[0]}' if len(n)==1 or n[0]==n[-1] else f'ص {n[0]} – {n[-1]}' if len(n)==2 else 'ص '+'، '.join(map(str,n)))
def quiz(q,seed,tagset='',g=3,lvl='k'):
    n=len(q['op']); right=q['op'][q['r']]; oth=[o for k,o in enumerate(q['op']) if k!=q['r']]; pos=seed%n; op=oth[:pos]+[right]+oth[pos:]
    fg=q['fig']; ch=bool(fg) and fg[0] in 'BL'; f=''
    if fg: f=B.fig((fg[0],ar(fg[1]) if fg[0]=='T' else fg[1]))
    if ch: f=f'<div class="lxFigW">{f}</div>'
    return f'<div class="quiz lxQ{" lxSplit" if ch else ""}" data-right="{pos}" data-lv="{lvl}"{f" data-set={chr(34)}{tagset}{chr(34)}" if tagset else ""}{f" data-les={chr(34)}{q["n"]}{chr(34)}" if q["n"] else ""}><p class="q">{R(q["q"])}</p>{f}<div class="opts">'+''.join(f'<button class="opt" type="button">{R(o)}</button>' for o in op)+f'</div><div class="fb"></div><div class="why">{R(q["w"])}</div></div>'
def qa(q,a,g,lbl=None): return f'<div class="qa"><p class="q">{R(q)}</p><button class="ansBtn" type="button">إظهار الإجابة</button><div class="ans"><span class="lbl">{lbl or T(g,"إجابة مقترحة","إِجَابَةٌ مُقْتَرَحَةٌ")}</span>{R(a)}</div></div>'
def table(rows,g):
    n=max(len(r) for r in rows); cell=lambda c:'<span class="bkDots"></span>' if re.fullmatch('…+',c) else R(c)
    return '<table class="cmp bkT'+(' bkWide' if n>3 else '')+'"><tr>'+''.join(f'<th>{R(c)}</th>' for c in rows[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{cell(c)}</td>' for c in r)+'</tr>' for r in rows[1:])+'</table>'
def flow(v): return '<ol class="bkFlow">'+''.join(f'<li><span>{R(x.strip())}</span></li>' for x in v.split('|'))+'</ol>'
def lab(v,g):
    p=[x.strip() for x in v.split('//')]; opts=[]; labels=None
    title,unit=p[0],p[1]; rest=p[2:]
    if not re.search(r':\s*[\d٫.]+(\s*,|$)',rest[-1]) and not re.search(r':\s*[\d٫.]+(\s*,|$)',rest[-2]): labels=[x.strip() for x in rest.pop().split(',')]
    concl=rest.pop()
    for o in rest: a,b=o.rsplit(':',1); opts.append([a.strip(),[float(x.strip().replace('٫','.')) for x in b.split(',')]])
    n=len(opts[0][1]); assert all(len(o[1])==n for o in opts); avg=labels is None
    labels=labels or [T(g,'المحاولة ','الْمُحَاوَلَةُ ')+str(i+1) for i in range(n)]; assert len(labels)==n
    mx=max(x for _,v_ in opts for x in v_) or 1; num=lambda x:ar(('%g'%round(x,1)).replace('.','٫'))
    h=f'<div class="lxLab"><p class="labq">{R(title)} <small>{R(unit)}</small></p><table class="cmp bkT" style="--n:{n+avg}"><tr><th>{T(g,"الحالة","الْحَالَةُ")}</th>'+''.join(f'<th>{R(x)}</th>' for x in labels)+(f'<th>{T(g,"المتوسط","الْمُتَوَسِّطُ")}</th>' if avg else '')+'<th><span class="vh">تجربة</span></th></tr>'
    for a_,v_ in opts:
        h+=f'<tr><td class="ln">{R(a_)}<i class="bar"><u></u></i></td>'+''.join(f'<td class="lc" data-h="{esc(ar(labels[z]))}" data-v="{num(x)}" data-w="{round(x/mx*100)}">؟</td>' for z,x in enumerate(v_))+(f'<td class="lc avg" data-h="{T(g,"المتوسط","الْمُتَوَسِّطُ")}" data-v="{num(sum(v_)/n)}">؟</td>' if avg else '')+f'<td><button type="button" class="lxBtn lxTryB">{T(g,"أجرّب","أُجَرِّبُ")}</button></td></tr>'
    return h+'</table></div>'+qa(T(g,'ماذا أستنتج من هذه البيانات؟','مَاذَا أَسْتَنْتِجُ مِنْ هَذِهِ الْبَيَانَاتِ؟'),concl,g)
def pedigree():
    def sq(x,y,f,t): return f'<rect x="{x-34}" y="{y-30}" width="68" height="60" fill="{"#5F4275" if f else "#fff"}" stroke="#5F4275" stroke-width="4"/><text x="{x}" y="{y+66}" text-anchor="middle" font-size="27">{t}</text>'
    def ci(x,y,f,t): return f'<circle cx="{x}" cy="{y}" r="34" fill="{"#5F4275" if f else "#fff"}" stroke="#5F4275" stroke-width="4"/><text x="{x}" y="{y+66}" text-anchor="middle" font-size="27">{t}</text>'
    L='stroke="#2B6CB0" stroke-width="4" fill="none"'
    return ('<svg class="lxFig bkPed" viewBox="0 0 900 380" role="img" aria-label="مخطط سلالة: للأب والأم غمازات، ولابن وابنتين غمازات، ولابن آخر لا غمازات له">'
      f'<path d="M476 60H356M416 60V150M170 150H662M170 150V196M334 150V196M498 150V196M662 150V196" {L}/>'
      +sq(510,60,1,'الأب')+ci(322,60,1,'الأم')+sq(662,226,1,'ابن')+sq(498,226,0,'ابن')+ci(334,226,1,'ابنة')+ci(170,226,1,'ابنة')
      +'<rect x="600" y="336" width="34" height="30" fill="#5F4275"/><text x="588" y="360" text-anchor="start" direction="rtl" font-size="26">له غمازات (صفة سائدة)</text><rect x="270" y="336" width="34" height="30" fill="#fff" stroke="#5F4275" stroke-width="4"/><text x="258" y="360" text-anchor="start" direction="rtl" font-size="26">بلا غمازات (متنحية)</text></svg>')
def blocks(b,g,seed=0,tagset='',lvl='k'):
    out=[]; i=0
    while i<len(b):
        k=b[i][0]; v=b[i][1]; j=i+1
        if k in 'l#tk':
            while j<len(b) and b[j][0]==k: j+=1
        G=b[i:j]
        if k=='p': out.append(f'<p class="t">{R(v)}</p>')
        elif k=='i' and needs(v): it=needs(v); out.append(f'<div class="lxNeed"><h3>{T(g,"أحتاج إلى","أَحْتَاجُ إِلَى")}</h3><ul class="list lxMat{" c2" if len(it)==4 else ""}">'+''.join(f'<li>{R(x)}</li>' for x in it)+'</ul></div>')
        elif k=='r': out.append(f'<div class="bkSide{"" if isinstance(v,list) else " fig"}"><div class="bkData">'+(table([[c.strip() for c in x.split('|')] for x in v],g) if isinstance(v,list) else blocks([v],g)[0])+'</div>'+blocks([b[j]],g,seed+j,tagset,lvl)[0]+'</div>'); j+=1
        elif k=='i': out.append(f'<div class="box idea">{R(v)}</div>')
        elif k=='n': out.append(f'<div class="box note">{R(v)}</div>')
        elif k=='s': out.append(f'<div class="box safe">⚠️ {R(v)}</div>')
        elif k=='a': out.append(f'<div class="box ask">{R(v)}</div>')
        elif k=='l': out.append('<ul class="list">'+''.join(f'<li><span class="lxLi">{R(x[1])}</span></li>' for x in G)+'</ul>')
        elif k=='#':
            st=G[0][2]-1 if G[0][2] else 0
            out.append(f'<ul class="list num"{f" style={chr(34)}counter-reset:n {st}{chr(34)}" if st>0 else ""}>'+''.join(f'<li><span class="lxLi">{R(x[1])}</span></li>' for x in G)+'</ul>')
        elif k=='t': out.append(table([[c.strip() for c in x[1].split('|')] for x in G],g))
        elif k=='k': out.append('<div class="cards bkK">'+''.join('<div class="card"><h3>{}</h3><p>{}</p></div>'.format(*[R(c.strip()) for c in x[1].split('|')]) for x in G)+'</div>')
        elif k=='e': out.append('<div class="cards bkE">'+''.join((lambda a:f'<div class="card"><span class="bkIco" aria-hidden="true">{a[0]}</span><p>{R(a[1])}</p></div>')(c.strip().split(' ',1)) for c in v.split('|'))+'</div>')
        elif k=='q': out.append(qa(v[0],v[1],g))
        elif k=='?': out.append(quiz(v,seed+i,tagset,g,lvl))
        elif k=='m': out.append(flow(v))
        elif k=='y': out.append(lab(v,g))
        elif k=='f': out.append(pedigree() if v=='ped' else B.fig((v[0],v[2:])))
        elif k=='h': pass
        i=j
    return out
# ---- تقدير ارتفاع الكتل عند تكبير ×١٫٦، ثم تقسيم الشريحة التي لا تتسع لذلك
LIM=690
def groups(b):
    out=[]; i=0
    while i<len(b):
        k=b[i][0]; j=i+1
        if k in 'l#tk':
            while j<len(b) and b[j][0]==k: j+=1
        elif k=='r': j=min(i+2,len(b))
        out.append(b[i:j]); i=j
    return out
def est(G):
    n=lambda t,w,z:max(1,math.ceil(len(strip(t if isinstance(t,str) else ' '.join(t)))*z*.325/w)); k=G[0][0]; v=G[0][1]
    if k=='p': return n(v,1400,54)*92+16
    if k in 'insa': return (110+math.ceil(len(needs(v))/3)*88 if needs(v) else n(v,1330,54)*90+66)
    if k in 'l#': return sum(n(x[1],1270,54)*84+42 for x in G)
    if k=='t':
        R_=[[c.strip() for c in x[1].split('|')] for x in G]; m=max(len(r) for r in R_); return sum(max(n(c,1380/m-40,46) for c in r)*66+26 for r in R_)
    if k in 'ek': return 260
    if k=='q': return n(v[0],1330,53)*84+72+n(v[1],1270,50)*80+112
    if k=='?': c=max(n(o,1330/len(v['op'])-50,48) for o in v['op']); return n(v['q'],1330,53)*84+c*72+48+n(v['w'],1300,45)*72+60+(330 if v['fig'] else 0)
    if k=='r': return max(len(v)*84,600)
    if k=='y': return 70+92*(len(v.split('//'))-2)+230
    return {'m':170,'f':400}.get(k,0)
def cut_run(G):
    """قائمة خطوات طويلة: نصفان متقاربان، والترقيم متصل."""
    W=[len(strip(x[1]))+40 for x in G]; j=min(range(1,len(G)),key=lambda j:abs(sum(W[:j])-sum(W[j:]))); a,b=G[:j],G[j:]
    if G[0][0]=='#': b=[(b[0][0],b[0][1],(G[0][2] or 1)+j)]+b[1:]
    return [a,b]
def pages_of(b):
    """يقسم كتل شريحة واحدة إلى شرائح يُقرأ نصها من آخر الصف. الأسئلة المتتابعة تبقى في شريحة واحدة، والعرض يُظهرها سؤالًا سؤالًا."""
    G=groups(b); real=[g for g in G if g[0][0]!='h']; f=lambda L:[x for g in L for x in g]; ask=lambda g:g[0][0] in 'q?'
    if sum(map(est,real))<=LIM or all(map(ask,real)): return [b]
    k=len(real)
    while k and ask(real[k-1]): k-=1
    if k<len(real):   # أسئلة في آخر الشريحة: إن اعتمدت على جدول أو رسم أو صور بقي ذلك أمام الطالب مع كل سؤال، وإلا انتقلت إلى شريحة تالية
        top,Q=real[:k],real[k:]; D=next((g for g in reversed(top) if g[0][0] in 'fe' or (g[0][0]=='t' and not any('…' in x[1] for x in g))),None)
        if D:
            side=D[0][0]=='f' or (D[0][0]=='t' and max(x[1].count('|') for x in D)<4); keep=(lambda q:[('r',[x[1] for x in D] if D[0][0]=='t' else D[0])]+q) if side else (lambda q:D+q)
            oth=[g for g in top if g is not D]; return (([f(top)] if sum(map(est,top))<=LIM else pages_of(f(oth))) if oth else [])+[keep(q) for q in Q]
        if top[-1][0][0]=='t' and sum(map(est,top))+est(Q[0])<=LIM: return [f(top+Q[:1])]+([f(Q[1:])] if Q[1:] else [])
        return pages_of(f(top))+[f(Q)]
    if len(real)==1:
        if real[0][0][0] in 'l#' and len(real[0])>2: return [p for part in cut_run(real[0]) for p in pages_of(part)]
        return [b]
    best=None
    for j in range(1,len(real)):
        a,c=real[j-1],real[j]
        if c[0][0] in 'ns' and j==len(real)-1 and est(c)<170: continue          # الملاحظة القصيرة تبقى مع ما قبلها
        w=max(sum(map(est,real[:j])),sum(map(est,real[j:])))
        if best is None or w<best[0]: best=(w,j)
    if best is None: return [b]
    return pages_of(f(real[:best[1]]))+pages_of(f(real[best[1]:]))
NEED=re.compile('^أحتاج إلى:?\\s*')
def needs(v):
    """«أحتاج إلى: كذا، وكذا…» تصير بطاقات أدوات."""
    if not isinstance(v,str) or not NEED.match(strip(v)): return []
    t=v[v.index(':')+1:].strip().rstrip('.') if ':' in v else ''; it=[x.strip() for x in t.split('،')]
    it=[it[0]]+[re.sub('^و\u064e?','',x) for x in it[1:]]; return it if len(it)>3 else []
def slide(kind,tag,h,s,body,core='',attrs='',cls=''): return f'<section class="slide bkS{(" "+cls) if cls else ""}" data-bk="{kind}"{f" data-core={chr(34)}{core}{chr(34)}" if core else ""}{attrs}>{B.head(tag,h,s)}\n<div class="body">{body}</div></section>\n'

# ---------------------------------------------------------------- الشرائح
def opener(c,o,CAT):
    g=c['g']; L=sorted([x for x in CAT if x['g']==g and x['t']==c['t'] and x['chapter']==c['chapter']],key=lambda x:x['n'])
    h=f'<div class="box idea bkBig"><b>{T(g,"الفكرة العامة","الْفِكْرَةُ الْعَامَّةُ")}:</b> {R(o["q"])}</div>'
    if len(L)==len(o['l']): h+=table([[T(g,'الدرس','الدَّرْسُ'),T(g,'السؤال الأساسي','السُّؤَالُ الْأَسَاسِيُّ')]]+[[x['title'],q] for x,q in zip(L,o['l'])],g).replace('bkT"','bkT bkOpen"',1)
    else: h+=blocks([('l',q) for q in o['l']],g)[0]
    h+=f'<div class="bkWords"><b>{T(g,"كلمات الفصل","كَلِمَاتُ الْفَصْلِ")}</b>'+''.join(f'<span>{R(w)}</span>' for w in o['v'])+'</div>'
    return slide('open','افتتاحية الفصل',f'الفصل {ORD[o["ch"]]}: {esc(c["chapter"])}',src(o['p']),h)
def extra(c,x):
    g=c['g']; tag=T(g,*TYPE[x['type']]); out=''
    for k,s in enumerate([dict(s,b=p) for s in x['slides'] for p in pages_of(s['b'])]):
        b=blocks(s['b'],g,int(c['id'])+k,'x'); out+=slide('extra',tag,R(x['title']),src(x['p']),f'<h3 class="bkH">{R(s["h"])}</h3>'+''.join(b),attrs=f' data-x="{x["type"]}"')
    return out
def safety(c,s): return ''.join(slide('safety',T(c['g'],'السلامة','السَّلَامَةُ'),R(x['h']),src(s['p']),''.join(blocks(x['b'],c['g'],1,'x'))) for x in s['slides'])
def fill(items,g):
    words=[a for _,a in items]; bank=sorted(words,key=lambda w:(len(w)*7+sum(map(ord,strip(w))))%11)
    gap=lambda a:f'<button type="button" class="bkGap" data-a="{esc(ar(a))}" aria-label="فراغ"><span>{R(a)}</span></button>'
    # علامة الترقيم تلازم الفراغ فلا تنزل وحدها إلى سطر جديد
    def line(s,a):
        x,y=s.split('____'); m=re.match(r'[.،؛:؟!)»]+',y); return R(x)+'<span class="nb">'+gap(a)+(esc(m.group(0)) if m else '')+'</span>'+R(y[m.end():] if m else y)
    li=''.join('<li><span class="lxLi">'+line(s,a)+'</span></li>' for s,a in items)
    return '<div class="bkFill"><div class="bkBank" role="group" aria-label="بنك الكلمات">'+''.join(f'<button type="button" class="bkWord" data-w="{esc(ar(w))}">{R(w)}</button>' for w in bank)+f'</div><ul class="list num">{li}</ul></div>'
def fig_or_long(q): return bool(q['fig']) or len(strip(q['q']+''.join(q['op'])))>190
def review(c,r):
    """مراجعة الفصل من الكتاب: المفردات، ثم المهارات والمفاهيم، ثم الفكرة العامة، ثم التقويم الأدائي، ثم نموذج الاختبار ونتيجته."""
    g=c['g']; s=src(r['p']); tag=T(g,'مراجعة الفصل','مُرَاجَعَةُ الْفَصْلِ'); out=''
    V=r['V']; per=4 if len(V) in(7,8) or g<=2 else 5; per=per if len(V)>6 else len(V) if len(V)<=5 else 3; n=-(-len(V)//per)
    for k in range(n):
        part=V[k*per:(k+1)*per]; h=T(g,'أكمل بالكلمة المناسبة','أُكْمِلُ بِالْكَلِمَةِ الْمُنَاسِبَةِ')
        w=fill(part,g)
        if k: w=w.replace('<ul class="list num">',f'<ul class="list num" style="counter-reset:n {k*per}">')
        out+=slide('rev',tag,h+(f' ({ar(k+1)} من {ar(n)})' if n>1 else ''),s,w)
    Q=r['Q']; k=0
    while k<len(Q):
        grp=[Q[k]]; k+=1
        if k<len(Q) and len(strip(''.join(grp[0]+Q[k])))<(430 if g>2 else 330): grp.append(Q[k]); k+=1
        out+=slide('rev',tag,T(g,'المهارات والمفاهيم العلمية','الْمَهَارَاتُ وَالْمَفَاهِيمُ الْعِلْمِيَّةُ'),s,''.join(qa(a,b,g) for a,b in grp))
    if r['G']: out+=slide('rev',tag,T(g,'الفكرة العامة','الْفِكْرَةُ الْعَامَّةُ'),s,f'<div class="qa bkBig"><p class="q">{R(r["G"][0])}</p><button class="ansBtn" type="button">إظهار الإجابة</button><div class="ans"><span class="lbl">{T(g,"إجابة مقترحة","إِجَابَةٌ مُقْتَرَحَةٌ")}</span>{R(r["G"][1])}</div></div>')
    if r['P']:
        t,st,cr=r['P']; out+=slide('rev',T(g,'التقويم الأدائي','التَّقْوِيمُ الْأَدَائِيُّ'),R(t),s,blocks([('#',x,0) for x in st],g)[0]+f'<div class="bkCr"><b>{T(g,"أقوّم عملي","أُقَوِّمُ عَمَلِي")}</b>'+''.join(f'<label><input type="checkbox"><span>{R(x)}</span></label>' for x in cr)+'</div>')
    qs=r['quiz']; k=0; nq=len(qs)
    while k<nq:
        a=k; grp=[qs[k]]; k+=1
        if not fig_or_long(grp[0]) and k<nq and not fig_or_long(qs[k]) and len(strip(''.join(x['q']+''.join(x['op'])+x['w'] for x in grp+[qs[k]])))<(430 if g>2 else 300): grp.append(qs[k]); k+=1
        lab=f'سؤال {ar(a+1)}'+(f' و{ar(a+2)}' if len(grp)>1 else '')+f' من {ar(nq)}'
        out+=slide('test',T(g,'نموذج اختبار','نَمُوذَجُ اخْتِبَارٍ'),T(g,'أختار الإجابة الصحيحة','أَخْتَارُ الْإِجَابَةَ الصَّحِيحَةَ'),lab,''.join(quiz(q,int(c['id'])+a+z,'r',g) for z,q in enumerate(grp)))
    return out
def result(c,names):
    g=c['g']; return slide('rres',T(g,'نتيجتي في الفصل','نَتِيجَتِي فِي الْفَصْلِ'),T(g,'ما الدرس الذي أعود إليه؟','مَا الدَّرْسُ الَّذِي أَعُودُ إِلَيْهِ؟'),T(g,'لا تُرسل إلى أحد','تَبْقَى فِي جِهَازِي'),
        '<div class="lxResBox" style="width:100%;display:flex;flex-direction:column;gap:18px"><div class="lxNext">أجب عن أسئلة الاختبار لتظهر نتيجتك هنا.</div></div>',attrs=f' data-les="{html.escape(json.dumps(names,ensure_ascii=False),quote=True)}"')

# ---------------------------------------------------------------- درس كامل («أعمل كالعلماء»)
def lesson_html(c,L,tpl,gn):
    """يبني صفحة درس جديدة على قالب درس من الصف نفسه: الرأس والسكربتات منه، والشرائح من الحزمة."""
    g=c['g']; a=tpl.index('<section class="slide'); e=tpl.index('<div id="prog">'); head_,tail=tpl[:a],tpl[e:]
    b=re.search(r'<title>(.*?)</title>',head_,flags=re.S).group(1).split('–'); head_=head_.replace('–'.join(b),'–'.join(b[:-1]+[' '+esc(strip(L['title']))]),1)
    # من سكربت القالب نبقي التنقل والأسئلة، ونحذف محاكاة ذلك الدرس وألعابه
    m=re.search(r"(?s)(fb\.style\.color = '#C0392B';\s*\}\s*\}\);\s*\}\);\s*\}\);)(.*?)(/\* ---- لوحة المفاتيح ---- \*/)",tail); tail=tail[:m.end(1)]+'\n\n  '+tail[m.start(3):]
    k=tail.index('</script>')+9; j=re.search(r'<script src="[^"]*present/present\.js',tail).start(); tail=tail[:k]+'\n'+tail[j:]
    o=[f'''<section class="slide cover on"><div class="inner">
<div class="kicker">المملكة العربية السعودية — وزارة التعليم</div>
<div class="kicker">كتاب العلوم — الجزء الأول من المقرر — طبعة ١٤٤٧ / ٢٠٢٥</div>
<div class="rule"></div><h1>{R(L["title"])}</h1><div class="rule"></div>
<div class="meta">الصف {gn} الابتدائي<br>مدخل الكتاب<br>الطريقة العلمية والمهارات العلمية</div>
<div class="by">إعداد: نايف المطيري</div></div></section>
''']
    for s in L['ses']:
        for x in [dict(x,b=p) if x['tag']!='خروج' else x for x in s['slides'] for p in (pages_of(x['b']) if x['tag']!='خروج' else [0])]:
            tag=x['tag']; bye=tag=='خروج'; hw=next((b[1] for b in x['b'] if b[0]=='h'),'')
            body=''.join(blocks(x['b'],g,int(c['id'])+len(o)))
            ctr=' center' if all(b[0] in 'pek' for b in x['b']) else ''
            att=f' data-hs="{s["n"]}"'+(f' data-exit="1" data-hw="{html.escape(R(hw),quote=True)}"' if bye else '')
            o.append(f'<section class="slide bkS"{att}>{B.head("تقويم ختامي" if bye else esc(tag),R(x["h"]),src(x["p"]))}\n<div class="body{ctr}">{body}</div></section>\n')
    o.append(f'''<section class="slide endS"><div class="body center" style="justify-content:center">
<h1>{T(g,"انتهى الدرس","انْتَهَى الدَّرْسُ")}</h1><div class="name">إعداد: نايف المطيري</div>
<div class="small">العلوم — الصف {gn} الابتدائي — الجزء الأول من المقرر<br>مدخل الكتاب: الطريقة العلمية والمهارات العلمية<br>المصدر: كتاب الطالب، صفحات الكتاب: {ar(L["p"])} — طبعة ١٤٤٧ / ٢٠٢٥</div>
</div></section>
''')
    return head_+''.join(o)+tail

# ---------------------------------------------------------------- الفحص
def check():
    D=parse(); W=[]; HAR=re.compile('[\u064B-\u0652]'); LET=re.compile('[\u0621-\u064A]')
    BYC={x['id']:x for x in B.CAT}
    def vocal(i): c=BYC.get(i) or dict(g=int(i[0]),t=int(i[1])); return c['g']<=2
    def txt(w,t,i):
        if re.search('[A-Za-z]{3,}',t): W.append(f'{w}: حروف لاتينية: {t[:50]}')
        if t.count('*')%2: W.append(f'{w}: نجمة مفردة: {t[:50]}')
        if re.search(r'\d\.\d|[؟،؛:]{2,}|\s[؟،؛]|  ',t): W.append(f'{w}: ترقيم: {t[:60]}')
        if vocal(i):
            for word in re.findall('[\u0621-\u0652]+',t):
                pl=re.sub('[\u064B-\u0652]','',word)
                if len(pl)>=3 and pl not in('سم',) and len(HAR.findall(word))/len(LET.findall(word))<0.45: W.append(f'{w}: تشكيل ناقص «{word}»: {t[:40]}')
    nq=0; pos={}; seen={}
    def Q(w,q,i,n):
        nonlocal nq; nq+=1
        if len(q['op'])!=n and not (i[0]=='3' and len(q['op'])==3): W.append(f'{w}: خيارات {len(q["op"])}: {q["q"][:50]}')
        if q['r'] is None: W.append(f'{w}: بلا إجابة صحيحة: {q["q"][:50]}'); return
        if len({strip(o) for o in q['op']})!=len(q['op']): W.append(f'{w}: خيار مكرر: {q["q"][:50]}')
        if not q['w']: W.append(f'{w}: بلا تفسير: {q["q"][:50]}')
        L=[len(strip(o)) for o in q['op']]; r=L[q['r']]; o=[x for k,x in enumerate(L) if k!=q['r']]
        if r==max(L) and r>1.7*sum(o)/len(o) and r-max(o)>9: W.append(f'{w}: الصحيح أطول ({r}/{max(o)}): {q["q"][:50]}')
        k=strip(q['q']+''.join(q['op']));
        if k in seen: W.append(f'{w}: مكرر مع {seen[k]}: {q["q"][:40]}')
        seen[k]=w; pos[q['r']]=pos.get(q['r'],0)+1
        for t in [q['q'],q['w']]+q['op']: txt(w,t,i)
        if q['fig'] and q['fig'][0]=='T' and len({len(x.split('|')) for x in q['fig'][1].split('//')})!=1: W.append(f'{w}: جدول غير منتظم')
    def BL(w,bs,i,n):
        rows=[]
        for b in bs+[('.','')]:
            if b[0]=='t': rows.append(b[1].split('|')); continue
            if rows:
                if len({len(r) for r in rows})!=1 or len(rows)<2: W.append(f'{w}: جدول غير منتظم {[len(r) for r in rows]}: {rows[0]}')
                rows=[]
            if b[0]=='?': Q(w,b[1],i,n)
            elif b[0]=='q': [txt(w,t,i) for t in b[1]]
            elif b[0] in 'pinsalkmh#': txt(w,b[1],i)
    for i,o in D['O'].items(): txt('O'+i,o['q'],i); [txt('O'+i,x,i) for x in o['l']+o['v']]
    for i,X in list(D['X'].items())+[(i,[s]) for i,s in D['S'].items()]:
        for x in X:
            if not x['slides']: W.append(f'X{i}: بلا شرائح')
            for s in x['slides']: txt(f'X{i}',s['h'],i); BL(f'X{i} {x["title"][:18]}',s['b'],i,3 if i[0] in '12' else 4)
    for i,r in D['R'].items():
        for s,a in r['V']: txt('R'+i,s,i); txt('R'+i,a,i)
        for a,b in r['Q']+([r['G']] if r['G'] else []): txt('R'+i,a,i); txt('R'+i,b,i)
        if not r['G'] or not r['P'] or len(r['quiz'])<3 or len(r['V'])<3: W.append(f'R{i}: ناقصة V{len(r["V"])} Q{len(r["Q"])} G{bool(r["G"])} P{bool(r["P"])} ?{len(r["quiz"])}')
        for q in r['quiz']: Q('R'+i,q,i,3 if i[0] in '12' else 4)
    for i,L in D['L'].items():
        if [s['n'] for s in L['ses']]!=[1,2,3,4]: W.append(f'L{i}: الحصص {[s["n"] for s in L["ses"]]}')
        for s in L['ses']:
            for x in s['slides']: txt('L'+i,x['h'],i) if x['tag'] not in('موقع الدرس',) else 0; BL(f'L{i} {x["h"][:18]}',x['b'],i,3 if i[0]=='2' else 4)
    for g in '123456':
        for x in B.CAT:
            pass
    print('افتتاحيات',len(D['O']),'| إثراءات',sum(map(len,D['X'].values())),'| مراجعات',len(D['R']),'| دروس',len(D['L']),'| أسئلة',nq,'| مواضع الصحيح',dict(sorted(pos.items()))); print('\n'.join(W) or 'لا ملاحظات')
if __name__=='__main__':
    if '--check' in sys.argv: check()

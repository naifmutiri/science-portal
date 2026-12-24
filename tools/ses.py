#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ترتيب شرائح الدرس على أربع حصص: التهيئة والاستكشاف، ثم أقرأ وأتعلّم (١) و(٢)، ثم أراجع وأطبّق وأتوسّع،
ومع آخر درس في الفصل حصة لمراجعة الفصل. كل حصة تبدأ بافتتاحية وتنتهي ببطاقة خروج وواجب."""
import re,html,json,math,os
from collections import Counter
HERE=os.path.dirname(os.path.abspath(__file__))
W2=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
def bare(t): return re.sub(r'\s+',' ',html.unescape(re.sub(r'[\u064B-\u0652\u0670\u0640]','',re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(svg|script|style).*?</\1>',' ',t or ''))))).strip()

# ---------------------------------------------------------------- دور كل شريحة
RULES=[('loc','^موقع الدرس'),('goals','^(الأهداف|أهداف التعلم)'),('warm','^(أنظر وأتساءل|التهيئة|تمهيد)'),('prior','^(معرفة سابقة|المعرفة السابقة)'),('unit','^افتتاحية الوحدة|^الوحدة'),('chap','^(افتتاحية الفصل|مفردات الفكرة العامة|الفصل )'),
       ('vocab','^(المفردات|مفردات)'),('rskill','^مهارة القراءة'),('idea','^الفكرة الرئيسة'),('safe','^(السلامة|تعليمات السلامة)'),
       ('explore','^(أستكشف|نشاط استقصائي|أستخلص|محاكاة التجربة|أسجل|بيانات)'),
       ('chrev','^(مراجعة الفصل|نموذج اختبار|التقويم الأدائي|تقويم الأداء)'),
       ('review','^(مراجعة الدرس|الملخص|ملخص|خريطة|المطويات|تدريب إضافي|تقويم الدرس|أفكر وأتحدث|أكتب عن)'),
       ('extra','^(التركيز على|قراءة علمية|كتابة ?علمية|أعمل كالعلماء|العلوم والرياضيات$|الرياضيات في|مهن|العلوم والتقنية والمجتمع)'),
       ('ext','^(العلوم والكتابة|العلوم و|نشاط أسري|رؤية|ربط مع)'),
       ('final','^تقويم ختامي'),('exit','^(بطاقة الخروج|بطاقة خروج)'),('opt','^إثراء اختياري'),
       ('act','^(نشاط|إجابة النشاط)'),('check','^(أختبر نفسي|سؤال تحق)'),('fig','^(أقرأ|سؤال من الكتاب|جدول)'),('sim','^محاكاة')]
def role(i,n,attrs,tag,x):
    if i==0: return 'cover'
    if i==n-1 or 'endS' in attrs: return 'end'
    if 'science-plus' in attrs: return 'plus'
    if 'eSlide' in attrs: return 'enr'
    if tag=='أقرأ وأتعلم' and 'السؤال الأساسي' in bare(x): return 'idea'
    for r,p in RULES:
        if re.search(p,tag): return r
    return 'exp'
def slide_info(S):
    out=[]; n=len(S)
    for i,s in enumerate(S):
        x=s[:s.rindex('</section>')+10]; a=re.match(r'<section ([^>]*)>',x).group(1)
        t=re.search(r'(?s)<span class="tag"[^>]*>(.*?)</span>',x); h=re.search(r'(?s)<h2[^>]*>(.*?)</h2>',x); sr=re.search(r'(?s)<span class="src"[^>]*>(.*?)</span>',x)
        tg=bare(t.group(1)) if t else ''; sr=bare(sr.group(1)).translate(W2) if sr else ''
        pg=[int(v) for v in re.findall(r'(?<!\d)(\d{1,3})(?!\d)',re.split('[—–-] ?(?:الخطو|الشكل|سؤال|السؤال)',sr)[0])] if re.search('ص',sr) else []
        out.append(dict(x=x,r=role(i,n,a,tg,x),t=tg,h=bare(h.group(1)) if h else '',H=h.group(1).strip() if h else '',p=[v for v in pg if v>4 or re.search(r'ص\w* '+str(v)+r'\b',sr)],i=i,hs=(re.search(r'data-hs="(\d)"',a) or [0,0])[1],bye='data-exit="1"' in a))
    return out

# ---------------------------------------------------------------- أدوات القراءة
def T(g,plain,vocal): return vocal if g<=2 else plain
def ar(x): return str(x).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
def esc(t): return html.escape(t,quote=False)
def divs(x,cls):
    """كتل <div class="cls…"> كاملة مع ما بداخلها."""
    out=[]
    for m in re.finditer(r'<div class="'+cls+r'"[^>]*>',x):
        d=0
        for t in re.finditer(r'<div\b|</div>',x[m.start():]):
            d+=1 if t.group(0)!='</div>' else -1
            if d==0: out.append(x[m.start():m.start()+t.end()]); break
    return out
def inner(x,cls,tag='div'):
    m=re.search(r'<'+tag+r' class="'+cls+r'"[^>]*>',x)
    if not m: return ''
    d=0
    for t in re.finditer(r'<'+tag+r'\b|</'+tag+'>',x[m.start():]):
        d+=1 if not t.group(0).startswith('</') else -1
        if d==0: return x[m.end():m.start()+t.start()]
    return ''
NUM=re.compile(r'^\s*(?:<b>)?\s*[٠-٩\d]+\s*[.\-–)ـ]\s*(?:</b>)?\s*')
def denum(t):
    """يحذف رقم السؤال من أوله، ويُبقي الوسم متوازنًا إن كان الرقم داخله."""
    t=NUM.sub('',t).strip(); return '<b>'+t if t.count('</b>')>t.count('<b>') else t
def quizzes(x):
    Q=divs(x,'quiz'); assert len(Q)==len(re.findall(r'<div class="quiz"',x)),'سؤال غير مكتمل'
    return [re.sub(r'(<p class="q"[^>]*>)(.*?)(</p>)',lambda m:m.group(1)+NUM.sub('',m.group(2))+m.group(3),q,count=1,flags=re.S) for q in Q]
def qas(x):
    """أسئلة قصيرة مع إجاباتها، تصلح للاسترجاع: [(سؤال، جواب)]"""
    out=[]
    for d in divs(x,'qa'):
        q=re.search(r'(?s)<p class="q"[^>]*>(.*?)</p>',d); a=inner(d,'ans')
        if not q or not a or re.search(r'<(table|svg|img|ul|ol)',d): continue
        a=re.sub(r'(?s)<span class="lbl">.*?</span>','',a).strip(); out.append((denum(q.group(1)),a))
    return out
def vocab(I):
    out=[]
    for s in I:
        if s['r'] not in('vocab','chap') : continue
        for d in divs(s['x'],'card'):
            h=re.search(r'(?s)<h([34])[^>]*>(.*?)</h\1>',d); p=re.search(r'(?s)<p[^>]*>(.*?)</p>',d)
            if h and p: out.append((s['r'],bare_v(h.group(2)),bare_v(p.group(1))))
        if s['r']=='vocab' or 'مفردات' in s['h']+s['t']:
            for r in re.findall(r'(?s)<tr>(.*?)</tr>',s['x']):
                c=re.findall(r'(?s)<td[^>]*>(.*?)</td>',r)
                if len(c)==2: out.append((s['r'],bare_v(c[0]),bare_v(c[1])))
    return [(r,t,d) for r,t,d in out if t and len(bare(d))>8]
def bare_v(t): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',t))).strip().rstrip('.')
AFF=re.compile('^(?:وال|بال|كال|فال|لل|ال|و|ف|ب|ل|ك)(?=...)')
def stem(w):
    w=re.sub('[أإآٱ]','ا',w).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي'); w=AFF.sub('',w)
    for e in('ات','ين','ون','ها','هم','نا','ان','يه','ه','ي'):
        if w.endswith(e) and len(w)-len(e)>=3: w=w[:-len(e)]; break
    return w
STOP=set(map(stem,'من في على الى عن مع ما ماذا هل كيف هو هي هذا هذه التي الذي اي كل بعض لا لم ان او ثم حين عند اذا لان منها فيها به بها له لها يكون تكون كان بين الاتيه الاتي اجابه اظهار مقترحه نموذجيه الكتاب صفحه سوال الصوره اذكر اوضح لماذا متي اين مثل غير احد شيء اكثر اقل يسمي تسمي'.split()))
def words(t): return [w for w in (stem(x) for x in re.findall('[\u0621-\u064A]{3,}',bare(t))) if w not in STOP]

# ---------------------------------------------------------------- التقسيم
WT=dict(exp=2,fig=1.6,check=2.4,sim=3,act=3.4,ext=2,safe=1,opt=1.5,idea=1,explore=3)
def enr_kind(h):
    if h.startswith('بطاقات المفردات'): return 'flash'
    if re.match('لعبة|تحدي الوقت|تحد',h): return 'game'
    if re.match('العلوم في حياتي|مشروعي',h): return 'life'
    if re.match('أقيم تعلمي',h): return 'self'
    return 'enr'
def is_check(s): return s['r']=='check' or bool(re.match('أتحقق|سؤال تحقق|أختبر نفسي',s['h']))
def cont(s): return bool(re.search('— تابع|تابع$',s['h'])) or s['h']=='الإجابة'
def split(I):
    """يفرز شرائح الدرس: ما قبل الاستكشاف، والاستكشاف، والشرح بترتيب صفحات الكتاب، وما بعد «مراجعة الدرس»."""
    R=[s['r'] for s in I]; n=len(I); rv=next((k for k,r in enumerate(R) if r=='review'),n)
    ex=[k for k in range(rv) if R[k]=='explore']; main_ex=[k for k in ex if re.match('أستكشف|نشاط استقصائي|أستخلص|أسجل|بيانات',I[k]['t']) and I[k]['p']]
    P=set(); 
    if main_ex: cnt=Counter(p for k in main_ex for p in I[k]['p'] if p>8); P={p for p,_ in cnt.most_common(1)}
    X=[k for k in ex if not P or not I[k]['p'] or set(I[k]['p'])&P]; lo,hi=(X[0],X[-1]) if X else (n,-1)
    pre=[]; clu=[]; main=[]; late=[]; first=next((k for k in range(1,rv) if R[k]=='exp'),rv); late_x=lo>first+3
    for k in range(1,rv):
        s=I[k]; r=R[k]
        if r in('enr','plus','end','exit','final','chrev'): continue
        if k in X: clu.append(k); continue
        on=bool(P) and bool(set(s['p'])&P); off=bool(s['p']) and not on
        if r in('loc','goals','warm','prior','unit','chap','vocab','rskill'): pre.append(k); continue
        if r=='idea': pre.append(k); continue
        if k<lo and not late_x and X: pre.append(k); continue
        if X and lo<=k<=hi+1 and r in('safe','act','sim','fig') and not (off and r!='safe'): clu.append(k); continue
        if on and r in('act','sim') : clu.append(k); continue
        if late_x and k>lo: late.append(k); continue
        main.append(k)
    for k in late:   # نشاط الكتاب ومحاكاته بعد الاستكشاف: يعودان إلى موضعهما في الشرح بحسب رقم الصفحة
        p=max(I[k]['p'] or [0]); pos=len(main)
        if p:
            c=[j for j,m in enumerate(main) if I[m]['p'] and min(I[m]['p'])<=p]
            if c: pos=c[-1]+1
        while pos<len(main) and main[pos] in late and main[pos]<k: pos+=1
        main.insert(pos,k)
    # المحاكاة بعد خطوات التجربة لا قبلها
    sm=[k for k in clu if I[k]['t'].startswith('محاكاة') and k<(main_ex[0] if main_ex else 0)]
    if sm:
        rest=[k for k in clu if k not in sm]; at=next((j for j,k in enumerate(rest) if 'خطوات' in I[k]['h']),len(rest)-1)+1; clu=rest[:at]+sm+rest[at:]
    return pre,sorted(clu,key=clu.index),main,rv
def topic(s):
    """شريحة تشرح فكرة جديدة من الكتاب (لا تتمة، ولا جدول يلخّص ما سبق)."""
    return s['r']=='exp' and not cont(s) and not is_check(s) and not re.match('جدول|مقارنة|مقارنه|حقيقة|ملخص|أقارن|الربط|رؤية|أمثلة|من حياتي|قال تعالى|قال رسول',s['h'])
def cuts():
    """مواضع قطع يدوية: رقم الدرس، ثم أول كلمات عنوان الشريحة التي تبدأ بها الحصة الثالثة."""
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cuts.txt'); out={}
    if os.path.exists(f):
        for l in open(f,encoding='utf-8'):
            l=l.split('#')[0].strip()
            if l: k,v=l.split(None,1); out[k]=v.strip()
    return out
CUTS=cuts()
def boundary(I,main,w=''):
    """موضع تقسيم الشرح بين الحصتين الثانية والثالثة: نصف أفكار الكتاب في كل حصة ما أمكن، والقطع بعد «أختبر نفسي»."""
    if w in CUTS: return next(j for j,k in enumerate(main) if j and bare(I[k]['h']).startswith(CUTS[w]))
    W=[WT.get(I[k]['r'],2)*(.5 if cont(I[k]) else 1) for k in main]; tot=sum(W); R=[topic(I[k]) for k in main]; nr=sum(R); best=None
    PG=sorted({p for k in main for p in I[k]['p'] if p>8}); half=lambda x,n:abs(x/n-.5) if n else 0
    for j in range(2,len(main)-1):
        a,b=I[main[j-1]],I[main[j]]; act=lambda x:x['r']=='act' or (x['r']=='sim' and 'نشاط الكتاب' in x['h'])
        if cont(b) or (act(a) and (act(b) or b['r']=='safe')) or a['r']=='safe' or (act(a) and b['r'] in('sim','explore')): continue
        r=sum(R[:j]); top=max([p for k in main[:j] if topic(I[k]) for p in I[k]['p'] if p>8] or [0])
        d=.8*half(sum(W[:j]),tot)+.5*half(sum(p<=top for p in PG),len(PG))+(.8*half(r,nr)+(.5 if r in(0,nr) else 0) if nr>1 else 0)
        same=bool(a['p'] and b['p'] and max(a['p'])==min(b['p'])); new=topic(b)
        c=d+(.15 if (b['r']=='exp' and not new) or (b['r']=='fig' and same) else 0 if is_check(a) and b['r'] in('exp','act','sim','fig') and not is_check(b) else .14 if (not same and new) or (act(b) and not act(a)) else .20 if new or b['r']=='fig' else .32)
        if best is None or c<best[0]: best=(c,j)
    return best[1] if best else max(1,len(main)//2)

# ---------------------------------------------------------------- الحصص
SES={1:('الحصة الأولى','الْحِصَّةُ الْأُولَى'),2:('الحصة الثانية','الْحِصَّةُ الثَّانِيَةُ'),3:('الحصة الثالثة','الْحِصَّةُ الثَّالِثَةُ'),4:('الحصة الرابعة','الْحِصَّةُ الرَّابِعَةُ'),5:('مراجعة الفصل','مُرَاجَعَةُ الْفَصْلِ')}
NAME={1:('أتهيأ وأستكشف','أَتَهَيَّأُ وَأَسْتَكْشِفُ'),2:('أقرأ وأتعلّم (١)','أَقْرَأُ وَأَتَعَلَّمُ (١)'),3:('أقرأ وأتعلّم (٢)','أَقْرَأُ وَأَتَعَلَّمُ (٢)'),4:('أراجع وأطبّق وأتوسّع','أُرَاجِعُ وَأُطَبِّقُ'),5:('أراجع الفصل كله','أُرَاجِعُ الْفَصْلَ كُلَّهُ')}
SHORT={1:('أستكشف','أَسْتَكْشِفُ'),2:('أتعلّم (١)','أَتَعَلَّمُ (١)'),3:('أتعلّم (٢)','أَتَعَلَّمُ (٢)'),4:('أطبّق وأتوسّع','أُطَبِّقُ'),5:('مراجعة الفصل','مُرَاجَعَةُ الْفَصْلِ')}
TIME={1:[(8,'أسترجع وأتهيأ','أَتَذَكَّرُ وَأَتَهَيَّأُ'),(22,'أستكشف','أَسْتَكْشِفُ'),(9,'المفردات','الْمُفْرَدَاتُ'),(6,'بطاقة خروج الحصة','بِطَاقَةُ الْخُرُوجِ')],
      2:[(6,'أسترجع الحصة السابقة','أَتَذَكَّرُ'),(24,'أقرأ وأتعلّم','أَقْرَأُ وَأَتَعَلَّمُ'),(9,'أختبر نفسي','أَخْتَبِرُ نَفْسِي'),(6,'بطاقة خروج الحصة','بِطَاقَةُ الْخُرُوجِ')],
      4:[(5,'أسترجع الحصة السابقة','أَتَذَكَّرُ'),(12,'أراجع الدرس','أُرَاجِعُ الدَّرْسَ'),(16,'أطبّق وأقيس مستواي','أُطَبِّقُ وَأَعْرِفُ نَتِيجَتِي'),(8,'أتوسّع','أَتَوَسَّعُ'),(4,'بطاقة الخروج','بِطَاقَةُ الْخُرُوجِ')],
      5:[(10,'مفردات الفصل','مُفْرَدَاتُ الْفَصْلِ'),(15,'المهارات والمفاهيم','الْمَهَارَاتُ وَالْمَفَاهِيمُ'),(14,'نموذج اختبار','نَمُوذَجُ اخْتِبَارٍ'),(6,'نتيجتي وخطوتي','نَتِيجَتِي')]}
TIME[3]=TIME[2]
def head(tag,h,src): return f'<div class="head"><span class="tag">{tag}</span><h2>{h}</h2>'+(f'<span class="src">{src}</span>' if src else '')+'</div>'
def sec(kind,n,tag,h,src,body,attrs=''): return f'<section class="slide lxS lxH" data-lx="{kind}"{attrs}>{head(tag,h,src)}\n<div class="body">{body}</div></section>\n'
def prange(L,I=None):
    p=sorted({v for s in L for v in s['p'] if v>8}); return (p[0],p[-1]) if p else None
def ptxt(p,g): return '' if not p else 'ص '+ar(p[0]) if p[0]==p[1] else f'ص {ar(p[0])} – {ar(p[1])}'
def strip_h(h): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',h)).strip()
def topics(L,k=4):
    """موضوعات الحصة من عناوين الشرح: الأسئلة أولًا، ثم أول عنوان في كل صفحة."""
    H=[]; seen=set()
    for s in L:
        if not(topic(s) or s['r']=='idea') or cont(s): continue
        h=re.sub(r'\s*\([٠-٩]\)$','',re.sub(r'\s*[—–]\s*تابع.*$','',strip_h(s['H']))); b=bare(h)
        if b in seen or len(b)>64 or re.match('قال تعالى|قال رسول|السؤال الأساسي|الفكرة الرئيسة|مقارنة|سؤال|أمثلة|من حياتي|أقارن',b): continue
        seen.add(b); H.append((h,'؟' in b,s['p'][:1]))
    q=[x for x in H if x[1]]; out=q[:k]
    if len(out)<min(k,3):
        pg=set(); 
        for x in H:
            if x in out: continue
            if len(out)>=max(3,len(q[:k])): break
            if x[2] and tuple(x[2]) in pg and len(H)>5: continue
            pg.add(tuple(x[2])); out.append(x)
    return [x[0] for x in sorted(out,key=H.index)]
def doing(L,g,k=1):
    """نشاط أو شكل تقوم عليه الحصة، يُكمل به هدف وحيد في شريحة الافتتاح."""
    out=[]
    for s in L:
        h=re.sub(r'\s*[—–]\s*.*$','',strip_h(s['H']))
        if s['r'] not in('act','sim','fig') or cont(s) or re.match('أقرأ|أتحقق|نشاط|الخطو|سؤال|أسئلة|إجاب|خطوات|أتواصل|بطاقات',bare(h)): continue
        t=T(g,'نشاط: ','نَشَاطٌ: ')+h if s['r'] in('act','sim') else T(g,'أقرأ الشكل: ','أَقْرَأُ الشَّكْلَ: ')+h
        if t not in out: out.append(t)
    return out[:k]
def opener(c,n,goals,p,ses_n,minutes=45,name=None,short={}):
    g=c['g']; st=''.join(f'<li class="{"done" if k<n else "now" if k==n else ""}"><b>{ar(k) if k<5 else "✓"}</b><span>{short.get(k) or T(g,*SHORT[k])}</span></li>' for k in range(1,ses_n+1))
    allq=all('؟' in x for x in goals)
    ti=T(g,'أجيب في نهاية الحصة عن','أُجِيبُ فِي نِهَايَةِ الْحِصَّةِ عَنْ') if allq and n in(2,3) else T(g,'في هذه الحصة','فِي هَذِهِ الْحِصَّةِ')
    return sec('open',n,T(g,*SES[n]),name or T(g,*NAME[n]),(T(g,'كتاب الطالب ','الْكِتَابُ ')+ptxt(p,g)) if p else '',
        f'<ol class="lxSteps">{st}</ol><div class="lxPlan"><div class="lxGoals"><h3>{ti}</h3><ul>'+''.join(f'<li>{x}</li>' for x in goals)+f'</ul></div><div class="lxTime"><h3>{T(g,"خطة الحصة","خُطَّةُ الْحِصَّةِ")}: {ar(minutes)} {T(g,"دقيقة","دَقِيقَةً")}</h3><!--TM--></div></div>',f' data-open="{n}"')
def stage_plan(n,L):
    """مراحل الحصة من شرائحها الفعلية: [(الدقائق، التسمية، موضع أول شريحة في L)]. أول L شريحة الافتتاح."""
    G=lambda r,x:(lambda m:bare(m.group(1)) if m else '')(re.search(r,x)); tg=[G(r'(?s)<span class="tag"[^>]*>(.*?)</span>',x) for x in L]; h2=[G(r'(?s)<h2[^>]*>(.*?)</h2>',x) for x in L]; at=[re.match(r'<section[^>]*>',x).group(0) for x in L]
    find=lambda f,a=1:next((i for i in range(a,len(L)) if f(i)),0); lx=lambda k:find(lambda i:f'data-lx="{k}"' in at[i]); N=dict((a,(m,a,b)) for v in TIME.values() for m,a,b in v)
    lab=lambda a,b,m,i:(m,a,b,i); ex=lx('exit')
    if n==1:
        e=find(lambda i:re.match('أستكشف(?! أكثر)|نشاط استقصائي|السلامة',tg[i])); z=find(lambda i:not re.match('أستكشف|أستخلص|السلامة|نشاط|محاكاة|إجابة',tg[i]),e+1) if e else 0; busy=e-1>=8
        A=[lab('أسترجع وأتهيأ','أَتَذَكَّرُ وَأَتَهَيَّأُ',12 if busy else 8,1)]; m=18 if busy else 22
        if z and z<ex:
            t=tg[z]; learn=bool(re.match('الشرح|شرح',t)); voc=bool(re.search('المفردات|الفكرة|السؤال الأساسي',t+h2[z]))
            A+=[lab('أستكشف','أَسْتَكْشِفُ',m-6 if learn else m,e),lab('أقرأ وأتعلّم','أَقْرَأُ وَأَتَعَلَّمُ',15,z) if learn else lab('المفردات','الْمُفْرَدَاتُ',9,z) if voc else lab('أتدرّب','أَتَدَرَّبُ',9,z)]
        else: A+=[lab('أستكشف','أَسْتَكْشِفُ',m+9,e)]
        return A+[lab('بطاقة خروج الحصة','بِطَاقَةُ الْخُرُوجِ',6,ex)]
    if n in(2,3):
        r=lx('rec'); a=r+1 if r else 1; aim=a+.72*(ex-a); B=[]
        for i in range(a+1,ex):
            q=G(r'(?s)<p class="q"[^>]*>(.*?)</p>',L[i]); test=bool(re.match('أختبر نفسي|سؤال من الكتاب|سؤال تحق|أتحقق',tg[i]) or re.match('أختبر نفسي',q)); prac=bool(re.match('نشاط|إثراء|تدريب|محاكاة|أقرأ|أستكشف|إجابة',tg[i])) or 'ansBtn' in L[i] or 'class="quiz' in L[i]
            if (test or prac) and '— تابع' not in h2[i]: B.append((abs(i-aim)/(ex-a)+(0 if test else .06),i,test))
            elif test or prac: B.append((abs(i-aim)/(ex-a)+(.05 if test else .1),i,test))
        i,t=(min(B)[1],any(z[2] for z in B if z[1]>=min(B)[1])) if B else (0,False)
        A=[lab('أسترجع الحصة السابقة','أَتَذَكَّرُ',6,r)] if r else []; m=24 if r else 30
        A+=[lab('أقرأ وأتعلّم','أَقْرَأُ وَأَتَعَلَّمُ',m if i else m+9,a)]+([lab('أختبر نفسي','أَخْتَبِرُ نَفْسِي',9,i) if t else lab('أطبّق وأتدرّب','أُطَبِّقُ وَأَتَدَرَّبُ',9,i)] if i else [])
        return A+[lab('بطاقة خروج الحصة','بِطَاقَةُ الْخُرُوجِ',6,ex)]
    if n==4:
        q=lx('rec'); res=lx('res'); bye=find(lambda i:re.match('بطاقة (ال)?خروج',tg[i])); I=[q,q+1 if q else 1,lx('mis'),res+1,bye]
        A=[(m,a,b,i) for (m,a,b),i in zip(TIME[4],I) if i]; return A if q else [(A[0][0]+5,*A[0][1:])]+A[1:]
    w=find(lambda i:'bkFill' not in L[i] and 'المفردات' not in h2[i],2); t=find(lambda i:'data-bk="test"' in at[i] or re.match('نموذج اختبار',tg[i])); r=find(lambda i:'data-bk="rres"' in at[i])
    own=t and tg[t].startswith('أختبر'); big=t and (r or len(L))-t>=9   # نموذج اختبار طويل: له عشرون دقيقة
    A=[(8 if big else 10,*TIME[5][0][1:],1),(11 if big else 15,*TIME[5][1][1:],w)]+([lab('أختبر نفسي' if own else 'نموذج اختبار','أَخْتَبِرُ نَفْسِي' if own else 'نَمُوذَجُ اخْتِبَارٍ',20 if big else 14,t)] if t else [])+([(6,*TIME[5][3][1:],r)] if r else [])
    return A
def set_stages(L,g,n,w=''):
    """يكتب خطة الحصة في شريحة الافتتاح، ويعلّم أول شريحة في كل مرحلة بـ data-st."""
    A=stage_plan(n,L); I=[x[3] for x in A]
    if not all(I) or I!=sorted(set(I)) or sum(x[0] for x in A)!=45: raise SystemExit(f'مراحل الحصة {n} ({w}): {A}')
    tm=''.join(f'<button type="button" class="lxMin" data-min="{m}"><b>{ar(m)}<small> د</small></b><span>{T(g,a,b)}</span></button>' for m,a,b,_ in A); L=list(L); L[0]=L[0].replace('<!--TM-->',tm,1)
    for k,i in enumerate(I,1): L[i]=re.sub(r'^(\s*<section class="slide[^"]*")',lambda m:f'{m.group(1)} data-st="{k}"',L[i],count=1)
    return L
def recall(c,n,Q,peer):
    """استرجاع الحصة السابقة: سؤالان بإجابتيهما، أو نشاط «أشرح لزميلي»."""
    g=c['g']; h=T(g,'ماذا أتذكّر من الحصة السابقة؟','مَاذَا أَتَذَكَّرُ مِنَ الْحِصَّةِ السَّابِقَةِ؟'); b=''
    if peer: b+=f'<div class="box ask"><b>{T(g,"أشرح لزميلي في دقيقة:","أَشْرَحُ لِزَمِيلِي:")}</b> '+T(g,' ثم ',' ثُمَّ ').join(peer)+'</div>'
    b+=''.join(f'<div class="qa"><p class="q">{q}</p><button class="ansBtn" type="button">إظهار الإجابة</button><div class="ans"><span class="lbl">{T(g,"الإجابة","الْإِجَابَةُ")}</span>{a}</div></div>' for q,a in Q)
    return sec('rec',n,T(g,'أسترجع','أَتَذَكَّرُ'),h,T(g,'دون الرجوع إلى الكتاب','دُونَ النَّظَرِ إِلَى الْكِتَابِ'),b)
def exit_slide(c,n,Q,hw,nxt):
    g=c['g']; b=''.join(Q)+f'<div class="lxHw"><p><b>{T(g,"واجبي","وَاجِبِي")}:</b> {hw}</p>'+(f'<p class="nx"><b>{T(g,"الحصة القادمة","الْحِصَّةُ الْقَادِمَةُ")}:</b> {nxt}</p>' if nxt else '')+'</div>'
    return sec('exit',n,T(g,'بطاقة خروج','بِطَاقَةُ الْخُرُوجِ'),T(g,'قبل أن نُنهي الحصة','قَبْلَ أَنْ نُنْهِيَ الْحِصَّةَ'),T(g,*SES[n]),b,f' data-exit="{n}"')
def vocab_quiz(c,t,d,pool,seed):
    g=c['g']; near=[x for x in pool if bare(x)!=bare(t)]; k=3 if g<=3 else 4
    near=sorted(dict.fromkeys(near),key=lambda x:(abs(len(bare(x).split())-len(bare(t).split())),near.index(x)))[:k-1]
    if len(near)<2: return ''
    pos=seed%(len(near)+1); op=near[:pos]+[t]+near[pos:]
    return f'<div class="quiz" data-right="{pos}"><p class="q">{T(g,"أيّ كلمة معناها","مَا الْكَلِمَةُ الَّتِي مَعْنَاهَا")}: «{esc(d)}»؟</p><div class="opts">'+''.join(f'<button class="opt" type="button">{esc(x)}</button>' for x in op)+'</div><div class="fb"></div></div>'
def by_hand():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'exitq.txt'); out={}
    if os.path.exists(f):
        for l in open(f,encoding='utf-8'):
            l=l.strip()
            if l and l[0]!='#': k,*v=[x.strip() for x in l.split('|')]; out.setdefault(k,[]).append(v)
    return out
HAND=by_hand()
def hand_quiz(v,seed):
    q,right,*w=v; pos=seed%(len(w)+1); op=w[:pos]+[right]+w[pos:]
    return f'<div class="quiz" data-right="{pos}"><p class="q">{esc(q)}</p><div class="opts">'+''.join(f'<button class="opt" type="button">{esc(x)}</button>' for x in op)+'</div><div class="fb"></div></div>'
def chapter_more():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'chq.txt'); out={}
    for l in open(f,encoding='utf-8'):
        l=l.strip()
        if l and l[0]!='#': k,*v=[x.strip() for x in l.split('|')]; out.setdefault(k,[]).append(v)
    return out
MORE=chapter_more()
def more_slides(c):
    """أسئلة تكمل نموذج الاختبار: سؤالان في الشريحة، ولكل سؤال رقم درسه ليُحسب في «ما الدرس الذي أعود إليه؟»."""
    L=MORE.get(c['id'],[]); g=c['g']; H=[]
    for k,(le,lv,q,right,*w,why) in enumerate(L):
        pos=(int(c['id'])+k*2)%(len(w)+1); op=w[:pos]+[right]+w[pos:]
        H.append((len(bare(q+' '.join(op))),f'<div class="quiz lxQ" data-right="{pos}" data-lv="{lv}" data-set="r" data-les="{le}" data-own="1"><p class="q">{esc(q)}</p><div class="opts">'+''.join(f'<button class="opt" type="button">{esc(o)}</button>' for o in op)+f'</div><div class="fb"></div><div class="why">{esc(why)}</div></div>'))
    out=[]; k=0
    while k<len(H):
        grp=[H[k]]; k+=1
        if k<len(H) and grp[0][0]+H[k][0]<170: grp.append(H[k]); k+=1
        out.append(f'<section class="slide bkS" data-bk="test">{head(T(g,"أختبر نفسي","أَخْتَبِرُ نَفْسِي"),T(g,"أختار الإجابة الصحيحة","أَخْتَارُ الْإِجَابَةَ الصَّحِيحَةَ"),T(g,"أسئلة إضافية","أَسْئِلَةٌ إِضَافِيَّةٌ"))}\n<div class="body">{"".join(h for _,h in grp)}</div></section>\n')
    return out,len(H)
def gives_away(t,d):
    a=set(words(t)); return bool(a) and len(a&set(words(d)))/len(a)>=.5

# ---------------------------------------------------------------- نموذج الاختبار في الفصل الثاني: أسئلة الاختيار تصير تفاعلية
OPT=re.compile(r'(?:^|<br\s*/?>|\s|\u00a0)(أ|ب|جـ|ج|د|هـ)\s*[–\-.)]\s+')
def mcq(d,les,seed,k):
    """سؤال اختيار مكتوب «أ – … ب – …» يتحول إلى سؤال تفاعلي، مع بقاء نص الكتاب كما هو."""
    m=re.search(r'(?s)<p class="q"[^>]*>(.*?)</p>',d); a=inner(d,'ans')
    if not m or not a or re.search(r'<(table|svg|img)',d): return None
    q=m.group(1).strip(); a=re.sub(r'(?s)<span class="lbl">.*?</span>','',a).strip()
    num=re.match(r'\s*(?:<b>)?\s*([٠-٩]+)',q); num=int(num.group(1).translate(W2)) if num else 0
    q2=NUM.sub('',q); P=list(OPT.finditer(q2)); L=[p.group(1).replace('ـ','') for p in P]
    if L not in(['أ','ب','ج'],['أ','ب','ج','د'],['أ','ب','ج','د','ه']): return None
    stem_=re.sub(r'(<br\s*/?>|\s)+$','',q2[:P[0].start()]).strip()
    op=[re.sub(r'(<br\s*/?>|\s)+$','',q2[P[i].end():(P[i+1].start() if i+1<len(P) else len(q2))]).strip().rstrip('.،؛') for i in range(len(P))]
    am=re.match(r'\s*(?:<b>|<strong>)?\s*(أ|ب|جـ|ج|د|هـ)\s*[–\-.):]',a)
    if not am or not stem_ or any(not bare(o) for o in op) or any(o.count('<')!=o.count('>') or len(re.findall('<b>',o))!=len(re.findall('</b>',o)) for o in op+[stem_]): return None
    r=L.index(am.group(1).replace('ـ','')); w=re.sub(r'(?s)^\s*(<b>|<strong>).*?(</b>|</strong>)','',a).strip() if re.match(r'\s*<(b|strong)>',a) else ''
    w=re.sub(r'^[\s.،؛:–-]+','',w); w=re.sub(r'^\((.*)\)\.?$',r'\1',w)
    if len(bare(w))<6: w=''
    pg=les.get(num); at=f' data-les="{pg}"' if pg else ''
    return num,f'<div class="quiz lxQ" data-right="{r}" data-lv="k" data-set="r"{at}><p class="q">{stem_}</p><div class="opts">'+''.join(f'<button class="opt" type="button">{o}</button>' for o in op)+'</div><div class="fb"></div>'+(f'<div class="why">{w}</div>' if w else '')+'</div>'
def refs(I,rng):
    """جدول «السؤال | المرجع» في الكتاب: {النموذج: {رقم السؤال: الدرس الذي أعود إليه}}. rng: مدى صفحات دروس الفصل."""
    out={}
    for s in I:
        if s['r']!='chrev' or 'المرجع' not in bare(s['x']) or 'نموذج' not in s['t']: continue
        t=s['t'] if '(' in s['t'] or not re.search('نموذج ١',s['h']) else s['t']+' (١)'
        for r in re.findall(r'(?s)<tr>(.*?)</tr>',s['x']):
            c=[bare(x).translate(W2) for x in re.findall(r'(?s)<td[^>]*>(.*?)</td>',r)]
            for a,b in zip(c[::2],c[1::2]):
                n=re.findall(r'\d+',a); p=re.findall(r'\d+',b)
                if not n or not p: continue
                le=next((k+1 for k,(x,y) in enumerate(rng) if x<=int(p[0])<=y),0)
                if le and not (len(p)>1 and not rng[le-1][0]<=int(p[-1])<=rng[le-1][1]):
                    for v in range(int(n[0]),int(n[-1])+1): out.setdefault(t,{})[v]=le
    return out
def one_qa(s):
    b=re.search(r'(?s)<div class="body[^"]*"[^>]*>(.*)</div>\s*</section>',s['x']); 
    if not b: return None
    q=divs(b.group(1),'qa'); return q[0] if len(q)==1 and q[0].strip()==b.group(1).strip() else None
def rebody(s,body,H=None):
    m=re.search(r'(?s)(<div class="body[^"]*"[^>]*>)(.*)(</div>\s*</section>)',s['x']); x=s['x'][:m.start()]+m.group(1)+body+m.group(3)
    if H is not None: x=re.sub(r'(?s)(<h2[^>]*>).*?(</h2>)',lambda z:z.group(1)+H+z.group(2),x,count=1)
    return x
def nearest(t,WL):
    """أقرب دروس الفصل إلى نص السؤال، إن كان الفرق واضحًا."""
    u=set(words(t)); sc=[sum(1/sum(w in o for o in WL) for w in u if w in L) for L in WL]; o=sorted(sc,reverse=True)
    return sc.index(o[0])+1 if len(o)>1 and o[0]>=1.4 and o[0]-o[1]>=.8 else 1 if len(o)==1 else 0
norng=lambda h:re.sub(r'\s*\([٠-٩\s–،و-]+\)\s*$','',h)   # «المفردات (١ – ٤)» ← «المفردات» حين تجمع الشريحة سؤالين من مجموعتين
def chapter_slides(I,c,rng,WL=()):
    """شرائح مراجعة الفصل الموجودة في الدرس: أسئلة الاختبار تفاعلية، والأسئلة القصيرة المتتابعة سؤالان في الشريحة."""
    ch=[s for s in I if s['r']=='chrev']; mp=refs(I,rng); out=[]; nq=0; pend=None
    base=lambda s:re.sub(r'\s*[—–]\s*تابع.*$','',strip_h(s['H']))
    def flush():
        nonlocal pend
        if pend: out.append(rebody(pend['s'],''.join(pend['b']),pend['h'])); pend=None
    for k,s in enumerate(ch):
        q=one_qa(s)
        if q is None: flush(); out.append(s['x']); continue
        z=mcq(q,mp.get(s['t'],{}),int(c['id'])+k,k)
        if z and 'data-les' not in z[1] and WL:
            le=nearest(z[1],WL)
            if le: z=(z[0],z[1].replace('data-set="r"',f'data-set="r" data-les="{le}"',1))
        kind='m' if z else 'q'; b=z[1] if z else q; nq+=bool(z); ln=len(bare(b)); h=base(s)
        if pend and pend['k']==kind and pend['s']['t']==s['t'] and pend['l']+ln<(330 if kind=='m' else 270) and pend['n']<(2 if kind=='m' else 3): pend['b'].append(b); pend['n']+=1; pend['l']+=ln; pend['h']=pend['h'] if norng(h)==h or h==pend['h'] else norng(pend['h']); continue
        flush(); pend=dict(s=s,b=[b],k=kind,n=1,l=ln,h='أختار الإجابة الصحيحة' if kind=='m' and re.match('الأسئلة|أختار',bare(h)) else h)
    flush(); return out,nq

# ---------------------------------------------------------------- الترتيب الكامل
def section_insert(L,E):
    """يضع شريحة الإثراء بعد مقطع الشرح الأقرب إلى موضوعها وقبل «أختبر نفسي»."""
    L=list(L); runs=[]; cur=[]
    for s in L:
        if cur and cur[-1]['r']=='check' and s['r']!='check': runs.append(cur); cur=[]
        cur.append(s)
    if cur: runs.append(cur)
    RW=[set(w for s in r for w in words(s['x'])) for r in runs]; add=[[] for _ in runs]; end=[]
    for e in E:
        if re.match('هل تعلم',e['h']): end.append(e); continue
        u=set(words(e['x'])); sc=[sum(1/sum(w in o for o in RW) for w in u if w in x) for x in RW]
        add[max(range(len(runs)),key=lambda k:(sc[k],k))].append(e)
    out=[]
    for r,a in zip(runs,add):
        k=len(r)
        while k>0 and r[k-1]['r']=='check': k-=1
        out+=r[:k]+a+r[k:] if k else r+a
    return out+end
def lean(A,B):
    """ميل نص إلى موضوع الحصة الثانية (سالب) أو الثالثة (موجب): كثافة كلماته في شرح كل منهما، فلا ترجح الحصة الأطول لطولها."""
    CA,CB=(Counter(w for s in L for w in words(s['x'])) for L in(A,B)); na,nb=sum(CA.values()) or 1,sum(CB.values()) or 1
    def f(t):
        v=0
        for w in set(words(t)):
            a,b=CA[w]/na,CB[w]/nb
            if a+b: v+=(b-a)/(a+b)
        return v
    return f
def share(E,plus,A,B):
    """يوزّع الإثراء على الحصتين الثانية والثالثة: بحسب موضوعه أولًا، ثم إلى الحصة الأخف زمنًا."""
    load=lambda L:sum(WT.get(s['r'],2)*(.5 if cont(s) else 1) for s in L); t=[load(A),load(B)]; out=([],[]); f=lean(A,B)
    for L,w8 in((E,.8),(plus,1.8)):
        got=([],[]); V={id(s):f(s['x']) for s in L}
        for s in sorted(L,key=lambda s:-abs(V[id(s)])):
            v=V[id(s)]; k=1 if v>=1.5 else 0 if v<=-1.5 and t[0]-t[1]<14 else 0 if t[0]<=t[1] else 1
            got[k].append(s); t[k]+=w8
        for k in(0,1): out[k].append(sorted(got[k],key=lambda s:L.index(s)))
    return out
def arrange(c,I,lx,bk,ctx):
    """يعيد [(الحصة، نص الشريحة)] بالترتيب الجديد، ومعلومات الحصص."""
    g=c['g']; w=c['id']; intro=any(s['hs'] for s in I); last=ctx['last']; log=[]
    R=lambda *r:[s for s in I if s['r'] in r]
    cover=I[0]; end=[s for s in I if s['r']=='end']; exitc=R('exit'); final=[q for s in R('final') if not s['bye'] for q in (divs(s['x'],'quiz[^"]*') if intro else quizzes(s['x']))]
    enr=[(enr_kind(s['h']),s) for s in R('enr')]; plus=R('plus'); voc=vocab(I); nxtname=lambda n:T(g,*NAME[n])
    X=lambda L:[s['x']+'\n' for s in L]
    ses={1:[],2:[],3:[],4:[],5:[]}; goals={}; bye={}
    if intro:
        for n in(1,2,3,4):
            L=[s for s in I if s['hs']==str(n)]; ses[n]=[s for s in L if not s['bye'] and s['r'] not in('exit','final')]; bye[n]=[s for s in L if s['bye']]
        main={n:ses[n] for n in ses}; name={n:t for n,t in ctx['names'].items()}
    else:
        pre,clu,mn,rv=split(I); name={}
        E=[s for k,s in enr if k=='enr']; j=boundary(I,mn,w); A=[I[k] for k in mn[:j]]; Bq=[I[k] for k in mn[j:]]
        WA=set(x for s in A for x in words(s['x'])); WB=set(x for s in Bq for x in words(s['x']))
        side=lambda t:sum((x in WB)-(x in WA) for x in set(words(t)))
        (ea,pa),(eb,pb)=share(E,plus,A,Bq)
        first=[I[k] for k in pre]; ex=[I[k] for k in clu]
        opening=[s for s in first if s['r'] in('unit','chap') or (s['r']=='vocab' and 'الفكرة العامة' in s['h'])]; rest=[s for s in first if s not in opening]
        late=[s for s in rest if s['r'] in('idea','vocab','rskill')]; early=[s for s in rest if s not in late]
        saf=[s for s in early if s['r']=='safe']; early=[s for s in early if s not in saf]
        aim=[s for s in early if s['r'] in('loc','goals')]; warm=[s for s in early if s not in aim]
        late=[s for s in late if s['r']=='idea']+[s for s in late if s['r']=='vocab']+[s for k,s in enr if k=='flash']+[s for s in late if s['r']=='rskill']
        ses[1]=dict(opening=opening,aim=aim,warm=warm,saf=saf,ex=ex,late=late); ses[2]=section_insert(A,ea)+pa; ses[3]=section_insert(Bq,eb)+pb
        after=[s for s in I[rv:] if s['r'] not in('enr','plus','end','exit','final')]; rev=[];xt=[];mode='r'
        for s in after:
            if s['r']=='chrev' and last: continue
            if s['r'] in('review','ext','chrev'): mode='r'
            elif s['r'] in('extra','opt'): mode='x'
            (rev if mode=='r' or (s['r']=='sim' and mode=='r') else xt).append(s)
        ses[4]=dict(rev=rev,xt=xt)
        main={1:ex+warm,2:A,3:Bq,4:[s for s in rev if s['r'] in('review','ext')] or rev}
        tilt=lean(A,Bq); side_q=[(tilt(q),k) for k,q in enumerate(final)]
        ov=ctx['ov'].get(w); cap=1 if len(final)<=3 else 2; a2=[];a3=[]
        if ov: a2,a3=ov
        elif len(final)>=2:
            o=sorted(side_q); a2=[k for v,k in o if v<0][:cap]; a3=[k for v,k in reversed(o) if v>0][:cap]
            for v,k in o:
                if not a2 and k not in a3: a2=[k]
            for v,k in reversed(o):
                if not a3 and k not in a2: a3=[k]
        elif len(final)==1: (a2 if side_q[0][0]<=0 else a3).append(0)
        if w+':2' in HAND: a2=[]
        if w+':3' in HAND: a3=[]
        a2.sort();a3.sort(); log=[len(final),a2,a3,[round(v,1) for v,_ in side_q]]
    nses=5 if (last and not intro and (R('chrev') or bk.get('R'))) else 4
    lo,hi=ctx['pg']; inl=lambda s:[v for v in s['p'] if lo<=v<=hi]   # صفحات الدرس نفسه فقط
    def pages_of(n):
        L=main[n]
        if n in(2,3):   # صفحات الأفكار التي تُشرح في الحصة، ومعها ما يليها من أسئلة ونشاط في صفحة بعينها
            own_=lambda M:[v for s in M if topic(s) and max(inl(s) or [0])-min(inl(s) or [0])<2 for v in inl(s)] or [v for s in M if topic(s) for v in inl(s)]
            T_=own_(L); top_=max([*T_,min(own_(main[3]) or [0])-1]) if n==2 and T_ else hi
            if T_: return prange([dict(p=T_+[v for s in L if len(set(s['p']))==1 for v in inl(s) if min(T_)<=v<=top_])])
        return prange([dict(p=inl(s)) for s in L if n<4 or max(s['p'] or [0])-min(s['p'] or [0])<3])
    P={n:pages_of(n) for n in(1,2,3,4)}
    if intro:   # صفحات ما يُدرَّس في الحصة، دون شرائح تغطي المدخل كله (الأهداف والملخص والمفردات)
        P={}
        for n in(1,2,3,4):
            v=sorted({p for x in ses[n] if x['r'] not in('loc','goals') and not re.match('موقع|الأهداف|أهداف|الملخص|ملخص|المفردات|محاكاة|أختبر|خريطة',x['t']) for p in x['p'] if p>7}); P[n]=(v[0],v[-1]) if v else None
    # المفردات: اثنتان في بطاقة خروج الأولى، واثنتان لاسترجاعها في الثانية
    own=[x for x in voc if x[0]=='vocab'] or voc; idea=bare(' '.join(s['x'] for s in R('idea','fig') if 'المفردات' in bare(s['x'])))
    if voc and not [x for x in voc if x[0]=='vocab'] or (g<=2 and c['t']==2):
        cand=voc or ctx['chvoc']; own=[x for x in cand if stem(bare(x[1]).split()[-1]) in words(idea)] or (cand if not idea else cand[:4])
    own=list({bare(x[1]):x for x in own}.values()); ok=[x for x in own if not gives_away(x[1],x[2]) and len(bare(x[2]))<125]
    pick=[ok[0],ok[-1]] if len(ok)>1 else ok; pool=[x[1] for x in own]+ctx['pool']
    vq=[z for z in(vocab_quiz(c,t,d,pool,int(w)+k) for k,(_,t,d) in enumerate(pick)) if z]
    if w+':1' in HAND: vq=[hand_quiz(v,int(w)+k) for k,v in enumerate(HAND[w+':1'])]
    others=[x for x in own if x not in pick] or pick; pair=others[:2] if len(others)>1 else (others+[x for x in pick if x not in others])[:2]
    voc_q=[(T(g,f'ما معنى «{esc(t)}»؟',f'مَا مَعْنَى «{esc(t)}»؟'),esc(d)+'.') for _,t,d in pair]
    if w+':2r' in HAND: voc_q=[(esc(q),esc(a)) for q,a in HAND[w+':2r']]
    # أسئلة استرجاع الحصتين الثالثة والرابعة من «أختبر نفسي» وأسئلة الكتاب
    def rq(L):
        z=[(q,a,s['r']) for s in L if s['r'] in('check','fig','act','exp') for q,a in qas(s['x'])]; z=[x for x in z if len(bare(x[0]))<150 and len(bare(x[0]+x[1]))<290 and not re.search('الصورة|الشكل|الجدول|المجاور|الخريطة|الرسم|أدناه|النشاط|إرشاد|هذه الأوراق|اللوحة|الصورتين|الصور |^مثال|^الإجابة|^إجابة',bare(x[0])) and len(bare(x[1]))>5]
        z.sort(key=lambda x:({'check':0,'fig':1}.get(x[2],2),len(bare(x[0]+x[1])))); out=[]
        for q,a,_ in z:
            q=re.sub(r'^\s*<(b|strong)>([^<]*)</\1>\s*',lambda m:'' if re.match('أختبر نفسي|أقرأ|أتحقق',bare(m.group(2))) else m.group(0),q)
            if len(out)<2 and bare(q) not in [bare(o[0]) for o in out]: out.append((q,a))
        return out
    top={n:(topics(main[n]) if n in(2,3) else []) for n in main}
    xname=next((strip_h(s['H']) for s in main.get(1,[]) if s['r']=='explore' and '؟' in s['h']),'') if not intro else ''
    typ=[t for t in dict.fromkeys(bare(re.search(r'(?s)<span class="tag"[^>]*>(.*?)</span>',z).group(1)) for z in bk.get('X',[]))]
    if not intro:
        goals={1:[T(g,'أتعرّف أهداف الدرس، وأربطه بما أعرف','أَعْرِفُ أَهْدَافَ الدَّرْسِ'),(T(g,'أستكشف: ','أَسْتَكْشِفُ: ')+xname) if xname else T(g,'أنفّذ نشاط الاستكشاف وأستنتج','أُنَفِّذُ نَشَاطَ الِاسْتِكْشَافِ'),T(g,'أتعلّم معاني المفردات','أَتَعَلَّمُ مَعَانِيَ الْمُفْرَدَاتِ')],2:top[2]+(doing(main[2],g) if len(top[2])<2 else []),3:top[3]+(doing(main[3],g) if len(top[3])<2 else []),
               4:[T(g,'أراجع أفكار الدرس ومفرداته','أُرَاجِعُ أَفْكَارَ الدَّرْسِ'),T(g,'أطبّق ما تعلّمته في مواقف جديدة','أُطَبِّقُ مَا تَعَلَّمْتُهُ'),T(g,'أعرف مستواي وخطوتي التالية','أَعْرِفُ نَتِيجَتِي')]+([T(g,'أتوسّع: ','أَتَوَسَّعُ: ')+('، '.join(typ[:2]))] if typ and g>2 else [])}
    else: goals={n:list(dict.fromkeys(re.sub(r'\s*[—–]\s*تابع.*$','',strip_h(s['H'])) for s in main[n] if s['r'] not in('loc','goals','safe') and s['t'] not in('المفردات','خريطة مفاهيم')))[:4] for n in(1,2,3,4)}
    goals={n:[x for x in v if x][:4] for n,v in goals.items()}
    peer=lambda n:[f'«{x}»' for x in top.get(n,[])[:2]] if not intro else []
    out=[]; add=lambda n,xs:out.extend((n,x) for x in xs)
    op=lambda n:opener(c,n,goals.get(n) or [T(g,*NAME[n])],P[n],nses,name=name.get(n),short=ctx['short'])
    # ---- الأولى
    add(1,[cover['x']+'\n',op(1)])
    if intro: add(1,X(ses[1][:2])+[lx['out']]+X(ses[1][2:]))
    else:
        S1=ses[1]; add(1,[lx['rev']]*bool(lx['rev'])+bk.get('O',[])+X(S1['opening'])+X(S1['aim'])+[lx['out']]+X(S1['warm'])+bk.get('S',[])+X(S1['saf'])+X(S1['ex'])+X(S1['late']))
    hw={1:T(g,f'أراجع المفردات، وأقرأ {ptxt(P[2],g)} من كتابي، وأكتب سؤالًا واحدًا عمّا قرأته.',f'أَقْرَأُ مَعَ أُسْرَتِي {ptxt(P[2],g)} مِنْ كِتَابِي.') if P[2] else T(g,'أراجع مفردات الدرس.','أُرَاجِعُ الْمُفْرَدَاتِ.'),
        2:T(g,f'أشرح لأحد أفراد أسرتي ما تعلّمته اليوم، ثم أقرأ {ptxt(P[3],g)} استعدادًا للحصة القادمة.',f'أَشْرَحُ لِأُسْرَتِي مَا تَعَلَّمْتُهُ، ثُمَّ أَنْظُرُ إِلَى {ptxt(P[3],g)}.') if P[3] else T(g,'أشرح لأحد أفراد أسرتي ما تعلّمته اليوم.','أَشْرَحُ لِأُسْرَتِي مَا تَعَلَّمْتُهُ الْيَوْمَ.'),
        3:T(g,f'أحلّ أسئلة «مراجعة الدرس» {ptxt(ctx["rvp"],g)} في دفتري.',f'أَحُلُّ أَسْئِلَةَ مُرَاجَعَةِ الدَّرْسِ {ptxt(ctx["rvp"],g)}.')}
    refl=f'<div class="box ask">{T(g,"أكتب في دفتري أهم فكرة تعلّمتها اليوم، وسؤالًا ما زال في ذهني.","أَقُولُ لِزَمِيلِي أَهَمَّ شَيْءٍ تَعَلَّمْتُهُ الْيَوْمَ.")}</div>'
    def bye_slide(n,qs):
        if intro: b=bye[n][0]; qs=divs(b['x'],'quiz[^"]*'); h=re.search(r'data-hw="([^"]*)"',b['x']).group(1); return exit_slide(c,n,qs,html.unescape(h),name.get(n+1,nxtname(n+1)))
        return exit_slide(c,n,qs or [refl],hw[n],nxtname(n+1))
    add(1,[bye_slide(1,vq)])
    # ---- الثانية والثالثة
    for n in(2,3):
        q=voc_q if n==2 and not intro else [(esc(x),esc(y)) for x,y in HAND.get(f'{w}:{n}r',[])] or rq(main[n-1])
        add(n,[op(n)]+([recall(c,n,q,peer(n-1) if len(q)<2 and n>2 else [])] if q or (n>2 and peer(n-1)) else [])+X(ses[n])+[bye_slide(n,[] if intro else [hand_quiz(v,int(w)+n) for v in HAND.get(f'{w}:{n}',[])] or [final[k] for k in(a2 if n==2 else a3)])])
    # ---- الرابعة
    q=[(esc(x),esc(y)) for x,y in HAND.get(w+':4r',[])] or rq(main[3]); add(4,[op(4)]+([recall(c,4,q,peer(3) if len(q)<2 else [])] if q or peer(3) else []))
    if intro:
        add(4,X(ses[4])); left=final
    else:
        add(4,X(ses[4]['rev'])+X([s for k,s in enr if k=='game'])); left=[z for k,z in enumerate(final) if k not in a2+a3]
    add(4,[lx['mis']]+lx['q'])
    for k in range(0,len(left),2): add(4,[f'<section class="slide">{head(T(g,"تقويم ختامي","تَقْوِيمٌ خِتَامِيٌّ"),T(g,"أختار الإجابة الصحيحة","أَخْتَارُ الْإِجَابَةَ الصَّحِيحَةَ"),"")}\n<div class="body">{"".join(left[k:k+2])}</div></section>\n'])
    add(4,[lx['res']])
    if not intro: add(4,X(ses[4]['xt'])+bk.get('X',[]))
    add(4,[lx['up']]+X([s for k,s in enr if k=='life'])+X([s for k,s in enr if k=='self'])+[lx['home']]+X(exitc))
    # ---- مراجعة الفصل
    if nses==5:
        cs,nq=chapter_slides(I,c,ctx['rng'],ctx['WL']); rs=bk.get('R',[]); nq+=sum(x.count('data-set="r"') for x in rs)
        gl=[T(g,'أراجع مفردات الفصل ومفاهيمه','أُرَاجِعُ مُفْرَدَاتِ الْفَصْلِ')]+([T(g,'أجيب عن الفكرة العامة: ','أُجِيبُ عَنِ الْفِكْرَةِ الْعَامَّةِ: ')+ctx['big']] if ctx['big'] else [T(g,'أجيب عن الفكرة العامة للفصل','أُجِيبُ عَنِ الْفِكْرَةِ الْعَامَّةِ')])+[T(g,'أختبر نفسي، وأعرف الدرس الذي أعود إليه','أَخْتَبِرُ نَفْسِي')]
        pg=prange([dict(p=s['p']) for s in R('chrev') if s['p'] and min(s['p'])>c_first(I)] or [dict(p=ctx['rp'])]) if (R('chrev') or ctx['rp']) else None
        P[5]=pg
        xs,nx=more_slides(c); nq+=nx
        add(5,[opener(c,5,gl,pg,5,name=T(g,'الفصل: ','الْفَصْلُ: ')+esc(c['chapter']))]+[x+'\n' for x in cs]+rs+xs+([ctx['rres']] if nq>=3 else []))
    out+=[(out[-1][0],x) for x in X(end)]
    out=[(n,re.sub(r'<section class="(slide[^"]*)"',lambda m:f'<section class="{m.group(1)}" data-h="{n}"',re.sub(r' data-hs="\d"','',x))) for n,x in out]
    # «— تابع» لا تبقى في عنوان شريحة انفصلت عمّا قبلها
    rt=lambda x:(lambda m:re.sub(r'\s*— تابع.*','',bare(m.group(1))) if m else '')(re.search(r'(?s)<h2[^>]*>(.*?)</h2>',x)); prev=''
    for i,(n,x) in enumerate(out):
        t=rt(x)
        if t!=prev and re.search(r'—\s*تابع\s*</h2>',x): out[i]=(n,re.sub(r'\s*—\s*تابع\s*</h2>','</h2>',x,count=1))
        prev=t
    out=[(n,z) for n,x in out for z in re.split(r'(?=<section class="slide)',x) if z.strip()]
    tail=len(end); body=out[1:len(out)-tail]; new=[]
    for n in range(1,nses+1): new+=[(n,x) for x in set_stages([x for k,x in body if k==n],g,n,w)]
    out=[out[0]]+new+out[len(out)-tail:]
    return out,dict(n=nses,p={k:v for k,v in P.items() if v},log=log)
def c_first(I): return max([0]+[max(s['p']) for s in I if s['r']=='goals' and s['p']])-1

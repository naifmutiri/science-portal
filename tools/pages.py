#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحات البوابة: بيانات بنك الأسئلة، وصفحة البنك، وصفحة المعلم، ويطوّر الصفحة الرئيسة وصفحات الصفوف.
يُشغَّل بعد tools/build.py. الاستعمال: python3 tools/pages.py <جذر الموقع>"""
import re,os,sys,json,html
from urllib.parse import quote
import build as B, book as K, ses as H
from build import CAT,GN,TN,LV,ROOT,BASE,SITE,SUB,FULL,VER,ar,strip,esc,rich,fig,parse_packs,domain
UNIT_ORD=['','الأولى','الثانية','الثالثة','الرابعة']
SVG=lambda p,c='':f'<svg {c}viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I=dict(book='<path d="M12 6.5C9.5 4.5 6 4 3 5v14c3-1 6.5-.5 9 1.5m0-14c2.5-2 6-2.5 9-1.5v14c-3-1-6.5-.5-9 1.5m0-14v14"/>',arrow='<path d="M19 12H5m6-6-6 6 6 6"/>',
 quiz='<rect x="4" y="3" width="16" height="18" rx="2.500"/><path d="m8 9 1.500 1.500L12 8m2.500 1.500H16M8 15l1.500 1.500L12 14m2.500 1.500H16"/>',teach='<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4m-4 0h8M8 12V9m4 3V7.500m4 4.500v-2"/>',
 down='<path d="M12 4v11m-4.500-4 4.500 4.500L16.500 11M5 20h14"/>',find='<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>',qr='<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2h-2zm4 0h2m-2 4h2v2m-6 0h2"/>',
 grid='<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/>',layers='<path d="m12 3 10 5-10 5L2 8l10-5Zm-9 9 9 5 9-5M3 16l9 5 9-5"/>',print='<path d="M7 9V4h10v5M7 17H5a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2M7 14h10v6H7z"/>')
def cnt(n,one,two,few,many,base):
    if n==1: return one
    if n==2: return two
    m=n%100; w=few if 3<=m<=10 else many if m>=11 else base
    return ar(f'{n:,}').replace(',','٬')+' '+w
Q=lambda n:cnt(n,'سؤال واحد','سؤالان','أسئلة','سؤالًا','سؤال'); L=lambda n:cnt(n,'درس واحد','درسان','دروس','درسًا','درس')

# ---------------------------------------------------------------- بيانات البنك
SKIP=[('3206','عدد البالونات الصغيرة'),('3208','عدد ساعات نضج'),('4208','سرعة الفهد كما'),('5106','سرعة ركض الغزال'),('5207','في جدول الكتاب'),('6209','في جدول الكتاب'),('5204','المدينة الأقل تغير')]
FIXQ=[('3201',' حسب الجدول',''),('3201',' حَسَبَ الْجَدْوَلِ',''),('6211','كيلوواط/ساعة','كيلوواط·ساعة')]
def base_quizzes(c):
    s=open(os.path.join(ROOT,c['href']),encoding='utf-8').read(); out=[]
    for m in re.finditer(r'<div class="quiz"[^>]*data-right="(\d+)"[^>]*>\s*<p class="q"[^>]*>(.*?)</p>\s*<div class="opts"[^>]*>(.*?)</div>',s,flags=re.S):
        q=re.sub(r'^\s*[٠-٩\d]+\s*[.\-)ـ]\s*','',m.group(2)).strip(); o=[x.strip() for x in re.findall(r'<button class="opt"[^>]*>(.*?)</button>',m.group(3),flags=re.S)]
        if any(c['id']==i and p in strip(q) for i,p in SKIP): continue
        for i,a,b in FIXQ:
            if c['id']==i: q=q.replace(a,b); o=[x.replace(a,b) for x in o]
        out.append(['k',q,'',o,int(m.group(1)),''])
    return out
LVR=re.compile('لماذا|ماذا يحدث|ماذا سيحدث|ماذا حدث|أتوقع|تتوقع|يدل|استنتج|أستنتج|تستنتج|ما السبب|يفسر|أفسر|يثبت|أفضل طريقة|كيف نعرف'); LVA=re.compile('كم |احسب|×|÷|وضع|وضعت|رأيت|شاهد|قاس|سجّل|سجل|عند |إذا |مثال|يشبه|أصنف|أي مما')
def level(q): t=strip(q['q']); return 'r' if LVR.search(t) else 'a' if q['fig'] or LVA.search(t) else 'k'
def book_quizzes(P):
    """أسئلة الكتاب الجديدة موزعة على دروسها: نماذج اختبارات الفصول، والإثراءات، ودروس «أعمل كالعلماء»."""
    BK=K.parse(); out={}; put=lambda i,q:out.setdefault(i,[]).append([level(q),K.R(q['q']),fig((q['fig'][0],ar(q['fig'][1]) if q['fig'][0]=='T' else q['fig'][1])) if q['fig'] else '',[K.R(o) for o in q['op']],q['r'],K.R(q['w'])])
    ch=lambda c:sorted([x for x in CAT if (x['g'],x['t'],x['chapter'])==(c['g'],c['t'],c['chapter'])],key=lambda x:x['n'])
    for i,r in BK['R'].items():
        C=ch(B.BY[i])
        for q in r['quiz']: put(C[q['n']-1]['id'] if q['n'] else i,q)
    for i,X in BK['X'].items():
        for x in X:
            for s in x['slides']:
                for b in s['b']:
                    if b[0]=='?': put(i,b[1])
    for i,L in BK['L'].items():
        for z in L['ses']:
            for s in z['slides']:
                for b in s['b']:
                    if b[0]=='?': put(i,b[1])
    # نماذج اختبارات الفصل الثاني: من الدروس المبنية، ما لا يعتمد منها على صورة
    for c in CAT:
        if c['t']==1: continue
        s=open(os.path.join(ROOT,c['href']),encoding='utf-8').read(); C=ch(c)
        for d in H.divs(s,'quiz lxQ'):
            if 'data-set="r"' not in d[:120]: continue
            q=re.search(r'(?s)<p class="q">(.*?)</p>',d).group(1); o=[x.strip() for x in re.findall(r'(?s)<button class="opt"[^>]*>(.*?)</button>',d)]; w=re.search(r'(?s)<div class="why">(.*?)</div>',d); le=re.search(r'data-les="(\d)"',d)
            own='data-own="1"' in d[:200]
            if (not own and re.search('صورة|الصور|شكل |الشكل|المجاور|الجدول|الخريطة|الرسم|المخطط|السابق|الآتي:|أعلاه|أدناه|المظلل',strip(q+' '.join(o)))) or len(set(map(strip,o)))<len(o): continue
            out.setdefault(C[int(le.group(1))-1]['id'] if le else c['id'],[]).append([re.search(r'data-lv="(\w)"',d).group(1) if own else level(dict(q=q,fig=None)),q,'',o,int(re.search(r'data-right="(\d+)"',d).group(1)),w.group(1) if w else ''])
    return out
def last_of(c): return not any((x['g'],x['t'],x['chapter'])==(c['g'],c['t'],c['chapter']) and x['n']>c['n'] for x in CAT)
def bank(P):
    BQ=book_quizzes(P); PG=json.load(open(os.path.join(B.HERE,'pages.json'),encoding='utf-8'))
    d=os.path.join(ROOT,'bank','data'); os.makedirs(d,exist_ok=True); tot={}
    for g in range(1,7):
        LS=[]
        for c in sorted([x for x in CAT if x['g']==g],key=lambda x:(x['t'],x['n'])):
            p=P[c['id']]; dm,sb=domain(c); qs=base_quizzes(c)+[[q['l'],rich(q['q']),fig(q['fig']),[rich(o) for o in q['op']],q['r'],rich(q['w'])] for q in p['q']]+BQ.get(c['id'],[])
            seen=set(); qs=[q for q in qs if not (strip(q[1]+''.join(q[3])) in seen or seen.add(strip(q[1]+''.join(q[3]))))]
            LS.append(dict(id=c['id'],t=c['t'],n=c['n'],ti=strip(c['title']) if g>2 else c['title'],u=strip(c['unit']),c=strip(c['chapter']),h=c['href'],d=dm,s=sb,p=PG[c['id']],ns=5 if c['n'] and last_of(c) else 4,o=[[l,rich(t)] for l,t in p['out']],f=rich(p['fix']),m=[rich(p['mis'][0]),rich(p['mis'][1]),rich(p['mis'][2])],x=[rich(p['up'][0]),rich(p['up'][1])],q=qs)); tot[c['id']]=len(qs)
        # ملف نصّ برمجي لا JSON: ليعمل البنك أيضًا عند فتح النسخة من القرص مباشرة
        open(os.path.join(d,f'g{g}.js'),'w',encoding='utf-8').write(f'(window.LXD=window.LXD||{{}})[{g}]='+json.dumps(dict(g=g,gn=GN[g],L=LS),ensure_ascii=False,separators=(',',':'))+';\n')
    open(os.path.join(ROOT,'assets','learn','lessons.js'),'w',encoding='utf-8').write('window.LXL='+json.dumps([[c['id'],strip(c['title']),c['g'],c['t'],strip(c['unit']),c['href'],keywords(c,P[c['id']])] for c in CAT],ensure_ascii=False,separators=(',',':'))+';\n')
    return tot

# كلمات البحث: مفردات الدرس وأهدافه ونواتجه، حتى يجد الباحث الدرس بالمفهوم لا بالعنوان وحده
STOP=set('في من على عن الى ان او ثم كل كيف ماذا هذا هذه التي الذي الذين ما لا مع بين هو هي هل اي اذكر اعرف اصف اقارن اميز احدد استنتج افسر اصنف احلل اسمي اوضح ارتب احسب اتوقع اختار اطبق نهايه الدرس اكون قادرا يتوقع الطالب يكون كما وردت كتاب الكتاب المصطلحات المصطلحان صفحه بعض اشياء شيء عند عندما اذا لكي منها منه فيها فيه به بها لها له ذلك تلك غير دون خلال حول الي وما وان ولا مثل اكثر اقل احد نوع ص قد تكون يسمي تسمي اساله بيانات بدليل دليل واذكر واصف واعلل واستنتج جدول وظيفه مهاره القراءه المفردات'.split())
def nz(t):
    t=re.sub('[أإآٱ]','ا',strip(t)); t=t.replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي'); return re.sub(r'\s+',' ',re.sub(r'[^\u0621-\u064A ]',' ',t)).strip()
def keywords(c,p):
    s=open(os.path.join(ROOT,c['href']),encoding='utf-8').read(); s=s[:s.index('<div id="prog">')]; W=[]; X=[]; T=set(nz(c['title']+' '+c['unit']).split())
    for x in re.split(r'(?=<section class="slide)',s)[1:]:
        m=re.search(r'<span class="tag"[^>]*>(.*?)</span>',x,flags=re.S); t=strip(m.group(1)) if m else ''
        if re.match('المفردات|مفردات|الأهداف|أهداف',t): W+=nz(re.sub(r'<(?:svg|script).*?</(?:svg|script)>|<div class="head">.*?</div>',' ',x,flags=re.S).replace('<',' <')).split()
        elif re.match('الشرح|شرح|ملخص|الملخص',t): X+=nz(' '.join(re.findall(r'<(?:h3|b|strong)[^>]*>(.*?)</(?:h3|b|strong)>',x,flags=re.S)).replace('<',' <')).split()
    W+=nz(' '.join(t for _,t in p['out'])+' '+c['chapter']).split(); W=W[:60]+X; out=[]
    for w in W:
        b=re.sub(r'^(?:و|ب|ل|ك)?ال(?=...)|^لل(?=...)','',w)
        if len(b)<3 or w in STOP or b in STOP or b in out or w in T or b in T: continue
        out.append(b)
    return ' '.join(out[:66])
# ---------------------------------------------------------------- أجزاء مشتركة
def nav(r,cur):
    X=[('home',r+'index.html','الرئيسية'),('grades',r+'index.html#grades','الصفوف'),('bank',r+'bank/index.html','بنك الأسئلة'),('teacher',r+'teacher/index.html','للمعلم')]
    return '<nav class="header-links" aria-label="القائمة الرئيسية">\n'+''.join(f'      <a href="{h}"'+(' aria-current="page"' if k==cur else '')+f'>{t}</a>\n' for k,h,t in X)+'    </nav>'
def headx(r,title,desc,img,url,css=True):
    return f'''<!--LX:HEAD:START-->
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website"><meta property="og:locale" content="ar_SA"><meta property="og:site_name" content="{SITE}">
  <meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
  <meta property="og:image" content="{BASE}assets/share/{img}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="{url}">
  <link rel="icon" href="{r}assets/icons/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{r}assets/icons/icon-180.png"><link rel="manifest" href="{r}manifest.webmanifest">
  <link rel="stylesheet" href="{r}assets/learn/site.css?v={VER}">
  <!--LX:HEAD:END-->
'''
NOTE='<p class="footer-note footer-unofficial">موقع تعليمي من إعداد معلم، وليس موقعًا رسميًّا لأي جهة. لا يجمع أي بيانات عن الطلاب.</p>'
def page(r,cur,title,desc,img,url,main,scripts,badge):
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#05231f">
  <meta name="description" content="{esc(desc)}">
  <title>{esc(title)} | {SITE}</title>
  <link rel="preload" href="{r}assets/cairo-arabic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{r}assets/portal.css?v={VER}">
  {headx(r,title+' — '+SITE,desc,img,url).strip()}
</head>
<body id="top" data-root="{r}">
<a class="skip-link" href="#main">تجاوز إلى المحتوى</a>
<header class="site-header">
  <div class="shell header-inner">
    <a class="brand" href="{r}index.html" aria-label="{SITE} — الصفحة الرئيسية">
      <span class="brand-mark">{SVG(I['book'])}</span>
      <span><span class="brand-name">{SITE}</span><span class="brand-caption">{SUB}</span></span>
    </a>
    {nav(r,cur)}
    <span class="term-badge">{SVG(I['grid'])}{badge}</span>
  </div>
</header>
{main}
<footer class="site-footer">
  <div class="shell footer-inner">
    <div><p class="footer-title">{FULL}</p><p class="footer-note">المرحلة الابتدائية · الفصلان الدراسيان الأول والثاني</p>{NOTE}</div>
    <div class="footer-signature"><p class="footer-note">إعداد وتقديم <span>نايف المطيري</span></p><p class="footer-note">نتعلّم، نتساءل، نكتشف.</p></div>
  </div>
</footer>
{scripts}
</body>
</html>
'''
def hero(r,kick,h1,desc,stats,crumb):
    return f'''  <section class="grade-hero" aria-labelledby="page-title"><div class="shell">
      <nav class="breadcrumb" aria-label="مسار الصفحة"><a href="{r}index.html">الرئيسية</a>{SVG('<path d="m14 6-6 6 6 6"/>')}<span aria-current="page">{crumb}</span></nav>
      <div class="grade-hero-inner"><div><p class="eyebrow">{kick}</p><h1 id="page-title">{h1}</h1><p class="hero-description">{desc}</p>
          <div class="grade-stats">{''.join(f'<span>{SVG(I[i])}{t}</span>' for i,t in stats)}</div></div></div>
  </div></section>'''
def write(p,s): f=os.path.join(ROOT,p); os.makedirs(os.path.dirname(f) or ROOT,exist_ok=True); open(f,'w',encoding='utf-8').write(s)
def once(s,a,b,w):
    if s.count(a)!=1: raise SystemExit(f'{w}: {s.count(a)} × {a[:80]}')
    return s.replace(a,b)
def clean(s): return re.sub(r'[ \t]*<!--LX:(\w+):START-->.*?<!--LX:\1:END-->\n?','',s,flags=re.S)

# ---------------------------------------------------------------- الاسم المعتمد
def identity(s):
    """الاسم الرسمي «بوابة العلوم بالإثراءات التعليمية»، ومختصره «بوابة العلوم». كان الموقع باسم «منصة العلوم» حتى ٢٤ ديسمبر ٢٠٢٦."""
    s=s.replace('منصة العلوم التفاعلية',FULL).replace('منصة العلوم',SITE)
    return re.sub(r'(<span class="brand-caption">)[^<]*(</span>)',lambda m:m.group(1)+SUB+m.group(2),s)
# ---------------------------------------------------------------- الصفحة الرئيسة
def counts(s):
    """بعد إضافة دروس «أعمل كالعلماء» في الفصل الأول للصفوف من الثاني إلى السادس."""
    s=s.replace('١٤٣ درسًا',ar(len(CAT))+' درسًا').replace('٧١ درسًا','٧٦ درسًا')
    return re.sub(r'(?s)<a [^>]*href="0[2-6]_[^"]*index\.html"[^>]*>.*?</a>',lambda m:m.group(0).replace('١٢ درسًا','١٣ درسًا'),s)
def home(P,tot):
    f=os.path.join(ROOT,'index.html'); s=identity(clean(open(f,encoding='utf-8').read())); n=sum(tot.values())
    s=re.sub(r'<nav class="header-links".*?</nav>',lambda m:nav('','home'),s,count=1,flags=re.S)
    s=re.sub(r'assets/portal\.css\?v=\d+','assets/portal.css?v='+VER,s); s=s.replace('science-globe.png','science-globe.webp'); s=counts(s)
    desc=re.search(r'<meta name="description" content="([^"]*)"',s).group(1)
    s=once(s,'</head>',headx('',FULL,desc,'portal',BASE)+'</head>','home'); s=s.replace('<body id="top">','<body id="top" data-root="">')
    s=once(s,'درسًا بعد درس.</p>\n','درسًا بعد درس.</p>\n'+f'''<!--LX:FIND:START-->
        <form class="find" id="find" role="search" action="#" onsubmit="return false">
          <label class="vh" for="q">ابحث عن درس باسمه أو برقمه</label>{SVG(I['find'])}
          <input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="ابحث عن درس، أو اكتب رقمه" role="combobox" aria-expanded="false" aria-controls="hits" aria-autocomplete="list">
          <ul id="hits" role="listbox" aria-label="نتائج البحث" hidden></ul>
        </form>
        <p class="resume" id="resume" hidden></p>
        <!--LX:FIND:END-->
''','home')
    tools=f'''<!--LX:TOOLS:START-->
      <div class="section-heading tools-heading"><div><p class="section-kicker">بعد الدرس</p><h2>أدوات التعلّم والتقويم</h2></div></div>
      <div class="tool-grid">
        <a class="tool-card" href="bank/index.html"><span class="tool-icon">{SVG(I['quiz'])}</span><h3>بنك الأسئلة</h3><p>{Q(n)} في المعرفة والتطبيق والاستدلال. تدريب بتفسير فوري، أو اختبار يبيّن مستوى التمكّن.</p><span class="card-cta">ابدأ التدريب {SVG(I['arrow'])}</span></a>
        <a class="tool-card" href="teacher/index.html"><span class="tool-icon">{SVG(I['teach'])}</span><h3>صفحة المعلم</h3><p>مصفوفة نواتج التعلم، وأوراق اختبار بنماذج متعددة، وبطاقات رموز الدروس، وسجل متابعة الإتقان.</p><span class="card-cta">افتح أدوات المعلم {SVG(I['arrow'])}</span></a>
        <a class="tool-card" href="teacher/index.html#offline" id="install"><span class="tool-icon">{SVG(I['down'])}</span><h3>تعمل بلا إنترنت</h3><p>ثبّت البوابة على الجهاز، واحفظ دروس صفك قبل الحصة، ثم اعرضها ولو انقطع الاتصال.</p><span class="card-cta">طريقة التثبيت {SVG(I['arrow'])}</span></a>
      </div>
      <!--LX:TOOLS:END-->
'''
    i=s.index('</section>\n</main>'); j=s.rindex('    </div>\n',0,i); s=s[:j]+tools+s[j:]
    s=once(s,'المرحلة الابتدائية · الفصلان الدراسيان الأول والثاني</p></div>','المرحلة الابتدائية · الفصلان الدراسيان الأول والثاني</p><!--LX:NOTE:START-->'+NOTE+'<!--LX:NOTE:END--></div>','home')
    s=s.replace('</body>',f'<!--LX:JS:START--><script src="assets/learn/site.js?v={VER}"></script><!--LX:JS:END-->\n</body>'); open(f,'w',encoding='utf-8').write(s)

# ---------------------------------------------------------------- صفحات الصفوف
def grades(P,tot):
    for g in range(1,7):
        for t in (1,2):
            C=sorted([c for c in CAT if c['g']==g and c['t']==t],key=lambda c:c['n']); d=C[0]['href'].split('/')[1 if t==2 else 0]; pre=('term2/' if t==2 else '')+d+'/'; r='../'*(1+(t==2)); f=os.path.join(ROOT,pre+'index.html'); w=f'g{g}t{t}'
            s=identity(clean(open(f,encoding='utf-8').read())); s=re.sub(r'<nav class="header-links".*?</nav>',lambda m:nav(r,'grades'),s,count=1,flags=re.S); s=re.sub(r'assets/portal\.css\?v=\d+','assets/portal.css?v='+VER,s)
            title=f'علوم الصف {GN[g]} الابتدائي — الفصل الدراسي {TN[t]}'; desc=re.search(r'<meta name="description" content="([^"]*)"',s).group(1)
            s=once(s,'</head>',headx(r,title,desc,w,BASE+quote(pre))+'</head>',w); s=re.sub(r'<body id="top"[^>]*>',f'<body id="top" data-root="{r}" data-g="{g}" data-t="{t}">',s)
            intro=next((c for c in C if c['n']==0),None)
            if intro:
                u=s.index('<section class="unit-section" id="unit-1"'); ic=re.search(r'<span class="lesson-icon">.*?</span>',s,flags=re.S).group(0); aw=re.search(r'<svg class="lesson-arrow".*?</svg>',s,flags=re.S).group(0)
                s=s[:u].rstrip(' \t')+f'''    <!--LX:INTRO:START--><section class="unit-section" aria-labelledby="unit-title-0"><div class="unit-heading"><span class="unit-number" aria-hidden="true">00</span><div><p class="unit-label">مدخل الكتاب</p><h3 id="unit-title-0">أعمل كالعلماء</h3></div></div><div class="chapter-grid"><section class="chapter-card" aria-label="الطريقة العلمية"><div class="chapter-heading"><p class="chapter-label">صفحات {ar(K.parse()['L'][intro['id']]['p'])}</p><h4>الطريقة العلمية والمهارات العلمية</h4></div><ol class="lesson-list"><li><a class="lesson-link" href="{intro['href'][len(pre):]}">{ic}<span class="lesson-text"><span class="lesson-order">مدخل الكتاب</span><span class="lesson-title">أعمل كالعلماء</span></span>{aw}</a></li></ol></section></div></section><!--LX:INTRO:END-->
    '''+s[u:]
                s=s.replace('١٢ درسًا','١٣ درسًا')
            for c in C:
                h=c['href'][len(pre):]; a=f'<a class="lesson-link" href="{h}">'; b=f'<a class="lesson-link" data-id="{c["id"]}" href="{h}">'
                if b not in s: s=once(s,a,b,w+c['id'])
                k=s.index(b); e=s.index('</span>',s.index('<span class="lesson-order">',k)); s=s[:e]+f'<!--LX:N{c["id"]}:START--> · رقم الدرس {ar(c["id"])}<!--LX:N{c["id"]}:END-->'+s[e:]
                e=s.index('</a>',k)+4; ns=5 if c['n'] and last_of(c) else 4
                s=s[:e]+f'<!--LX:S{c["id"]}:START--><span class="ses-links" role="group" aria-label="حصص درس {esc(strip(c["title"]))}"><i>الحصص</i>'+''.join(f'<a href="{h}#h{z}"'+(f' aria-label="الحصة {ar(z)}">{ar(z)}' if z<5 else '>مراجعة الفصل')+'</a>' for z in range(1,ns+1))+f'</span><!--LX:S{c["id"]}:END-->'+s[e:]
            # روابط الوحدة: تدريب واختبار تراكمي
            units=[]; 
            for c in C:
                if c['n']==0: continue
                if strip(c['unit']) not in units: units.append(strip(c['unit']))
            for i,u in enumerate(units,4 if t==2 else 1):  # ترقيم وحدات الفصل الثاني يبدأ من الرابعة
                ids=','.join(c['id'] for c in C if strip(c['unit'])==u); m=re.search(rf'<h3 id="unit-title-{i}">.*?</h3></div>',s); assert m,(w,i)
                s=s[:m.end()]+f'<!--LX:U{i}:START--><span class="unit-tools"><a href="{r}bank/index.html?l={ids}&amp;m=train">تدريب الوحدة</a><a href="{r}bank/index.html?l={ids}&amp;m=test">اختبار الوحدة</a></span><!--LX:U{i}:END-->'+s[m.end():]
            nq=sum(tot[c['id']] for c in C); bar=f'''<!--LX:TOOLS:START-->
    <div class="grade-tools"><a href="{r}bank/index.html?g={g}&amp;t={t}">{SVG(I['quiz'])}<span><b>بنك أسئلة الصف</b><small>{Q(nq)}</small></span></a><a href="{r}teacher/index.html?g={g}&amp;t={t}#outcomes">{SVG(I['teach'])}<span><b>نواتج التعلم وأدوات المعلم</b><small>توزيع الحصص، ومصفوفة، وأوراق</small></span></a><button type="button" id="saveGrade">{SVG(I['down'])}<span><b>حفظ دروس الصف</b><small id="saveMsg">لتعمل بلا إنترنت</small></span></button></div>
    <!--LX:TOOLS:END-->
'''
            k=s.index('<nav class="unit-navigation"'); k=s.rindex('\n',0,k)+1; s=s[:k]+bar+s[k:]
            s=re.sub(r'(<p class="footer-title">.*?</p><p class="footer-note">.*?</p>)(</div>)',lambda m:m.group(1)+'<!--LX:NOTE:START-->'+NOTE+'<!--LX:NOTE:END-->'+m.group(2),s,count=1,flags=re.S)
            s=s.replace('</body>',f'<!--LX:JS:START--><script src="{r}assets/learn/site.js?v={VER}"></script><!--LX:JS:END-->\n</body>'); open(f,'w',encoding='utf-8').write(s)
from pages_html import bank_main,teacher_main,not_found
if __name__=='__main__':
    P=parse_packs(); tot=bank(P); n=sum(tot.values()); home(P,tot); grades(P,tot)
    lv={k:0 for k in 'kar'}
    for g in range(1,7):
        for x in json.loads(open(os.path.join(ROOT,'bank','data',f'g{g}.js'),encoding='utf-8').read().split('=',2)[2].rstrip().rstrip(';'))['L']:
            for q in x['q']: lv[q[0]]+=1
    write('bank/index.html',page('../','bank','بنك الأسئلة','أسئلة علوم للصفوف الابتدائية في المعرفة والتطبيق والاستدلال: تدريب بتفسير فوري، واختبار يبيّن مستوى التمكّن، وأوراق اختبار جاهزة للطباعة.','bank',BASE+'bank/','<main id="main">\n'+hero('../','تدريب واختبار','بنك الأسئلة','أختار دروسي، ثم أتدرّب أو أختبر نفسي في ثلاثة مستويات: المعرفة والتطبيق والاستدلال. تبقى نتيجتي في جهازي ولا تُرسل إلى أحد.',[('quiz',Q(n)),('book',L(len(CAT))),('layers','٣ مستويات')],'بنك الأسئلة')+bank_main(SVG,I)+'</main>',f'<script src="../assets/learn/bank.js?v={VER}"></script>\n<script src="../assets/learn/site.js?v={VER}"></script>','الفصلان الدراسيان الأول والثاني'))
    write('teacher/index.html',page('../','teacher','صفحة المعلم','أدوات معلم العلوم: مصفوفة نواتج التعلم، وأوراق اختبار بنماذج متعددة، وبطاقات رموز الدروس، وسجل متابعة الإتقان، ودليل العرض في الصف.','portal',BASE+'teacher/','<main id="main">\n'+hero('../','أدوات التخطيط والتقويم','صفحة المعلم','نواتج التعلم لكل درس، وأوراق جاهزة للطباعة، ودليل مختصر للعرض في الصف. كل ما هنا مجاني ولا يحتاج إلى تسجيل.',[('teach',L(len(CAT))),('layers',cnt(3*len(CAT),'','','نواتج','ناتج','ناتج')+' تعلم'),('quiz',Q(n))],'للمعلم')+teacher_main(SVG,I)+'</main>',f'<script src="../assets/learn/teacher.js?v={VER}"></script>\n<script src="../assets/learn/site.js?v={VER}"></script>','الفصلان الدراسيان الأول والثاني'))
    write('404.html',not_found(BASE,SITE,VER))
    write('manifest.webmanifest',json.dumps(dict(name=FULL,short_name=SITE,description='عروض وأسئلة علوم تفاعلية للصفوف الابتدائية الستة. إعداد: نايف المطيري',lang='ar',dir='rtl',start_url='./index.html',scope='./',display='standalone',background_color='#05231f',theme_color='#05231f',icons=[dict(src='assets/icons/icon-192.png',sizes='192x192',type='image/png'),dict(src='assets/icons/icon-512.png',sizes='512x512',type='image/png'),dict(src='assets/icons/icon-mask.png',sizes='512x512',type='image/png',purpose='maskable')],shortcuts=[dict(name='بنك الأسئلة',url='./bank/index.html'),dict(name='صفحة المعلم',url='./teacher/index.html')]),ensure_ascii=False,indent=1))
    print('بنك الأسئلة:',n,lv,'| الصفحات جاهزة')

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بناء بوابة العلوم: يضيف إلى كل درس نواتج التعلم والأسئلة ومحتوى الكتاب، ويرتبه على أربع حصص.
آمن للتكرار: يقرأ الدروس الأصلية من tools/base.tar.xz ويكتب الناتج في جذر الموقع، فلا يبني فوق ناتج سابق.
الاستعمال: python3 tools/build.py <جذر الموقع> [أرقام دروس]"""
import re,sys,os,json,random,html,hashlib,glob,tarfile
from urllib.parse import quote
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..'))
ONLY=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
BASE='https://naifmutiri.github.io/science-portal/'; VER='6'; SITE='بوابة العلوم'; SUB='بالإثراءات التعليمية'; FULL=SITE+' '+SUB
CAT=json.load(open(os.path.join(HERE,'catalog.json'),encoding='utf-8')); BY={c['id']:c for c in CAT}
GN=['','الأول','الثاني','الثالث','الرابع','الخامس','السادس']; TN=['','الأول','الثاني']
LV={'k':'معرفة','a':'تطبيق','r':'استدلال'}
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
def ar(x): return str(x).translate(AR)
def strip(t): return re.sub(r'[\u064B-\u0652\u0670\u0640]','',re.sub(r'<[^>]+>','',t or '')).strip()
def esc(t): return html.escape(t,quote=False)
def rich(t): return re.sub(r'\{(.+?)\}',r'<bdi dir="ltr">\1</bdi>',re.sub(r'\*(.+?)\*',r'<b>\1</b>',esc(t.strip())))

# ---------------------------------------------------------------- الحزم
def parse_packs():
    P={}
    for f in sorted(glob.glob(os.path.join(HERE,'packs','*.txt'))):
        cur=None; q=None
        for ln,line in enumerate(open(f,encoding='utf-8'),1):
            line=line.rstrip('\n').strip()
            if not line or line.startswith('#'): continue
            if line[0]=='@': cur=dict(id=line[1:].split()[0],out=[],q=[]); P[cur['id']]=cur; q=None; continue
            k,v=line[0],line[2:].strip() if len(line)>2 else ''
            try:
                if k=='O': cur['out'].append((v[0],v[2:].strip()))
                elif k=='M': cur['mis']=[x.strip() for x in v.split('||')]; assert len(cur['mis'])==4
                elif k=='Q': m=re.match(r'([kar])(\d)\s+(.+)',v); q=dict(l=m.group(1),o=int(m.group(2)),q=m.group(3),op=[],r=None,w='',fig=None); cur['q'].append(q)
                elif k in 'TBL' : q['fig']=(k,v)
                elif k in '+-':
                    if k=='+': assert q['r'] is None; q['r']=len(q['op'])
                    q['op'].append(v)
                elif k=='W': q['w']=v
                elif k=='F': cur['fix']=v
                elif k=='U': cur['up']=[x.strip() for x in v.split('||')]; assert len(cur['up'])==2
                elif k=='H': cur['home']=[x.strip() for x in v.split('||')]; assert len(cur['home'])==3
                else: raise ValueError('سطر غير معروف')
            except Exception as e: raise SystemExit(f'{f}:{ln}: {e!r}: {line[:90]}')
    return P

# ---------------------------------------------------------------- الرسوم
def scale(lo,hi):
    """تدريج واضح للمحور: خطوة صحيحة (١ أو ٢ أو ٥ ومضاعفاتها) وعدد خطوط لا يزيد على ستة."""
    import math
    k=math.floor(math.log10(max(abs(lo),abs(hi),1e-9)))-1
    while True:
        for m in (1,2,2.5,5):
            if m==2.5 and k<1: continue
            st=m*10**k; a,b=math.floor(min(lo,0)/st+1e-9),math.ceil(max(hi,0)/st-1e-9)
            if b-a<=5: return st,a,b
        k+=1
def fnum(v): s=('%g'%v).replace('.','٫'); return ar(s)
def bar_svg(spec):
    parts=[p.strip() for p in spec.split('//')]; unit=parts[0]; D=[(a.split('|')[0].strip(),float(a.split('|')[1])) for a in parts[1:]]
    W,H,l,r,t,b=780 if len(D)<5 else 900,392,92,14,86,58; st,a0,b0=scale(0,max(v for _,v in D)); mx=st*b0; n=len(D); cw=(W-l-r)/n; bw=min(96,cw*0.56); o=[]
    for i in range(b0+1):
        y=H-b-(H-b-t)*i/b0; o.append(f'<line x1="{l}" y1="{y:.0f}" x2="{W-r}" y2="{y:.0f}" stroke="#D9DFE5" stroke-width="{2 if i else 3}"/><text x="{l-12}" y="{y+9:.0f}" direction="ltr" text-anchor="end" font-size="26" fill="#5A6675">{fnum(round(st*i,6))}</text>')
    for i,(a,v) in enumerate(D):
        x=W-r-cw*(i+.5); h=(H-b-t)*v/mx; y=H-b-h
        o.append(f'<rect x="{x-bw/2:.0f}" y="{y:.0f}" width="{bw:.0f}" height="{h:.0f}" rx="7" fill="var(--g)"/><text x="{x:.0f}" y="{y-11:.0f}" text-anchor="middle" font-size="30" font-weight="700">{fnum(v)}</text><text x="{x:.0f}" y="{H-17}" text-anchor="middle" font-size="29">{esc(a)}</text>')
    lab='؛ '.join(f'{a}: {fnum(v)}' for a,v in D)
    return f'<svg class="lxFig" viewBox="0 0 {W} {H}" role="img" aria-label="رسم بياني بالأعمدة ({esc(unit)}). {esc(lab)}"><text x="{W-r}" y="28" text-anchor="start" direction="rtl" font-size="28" font-weight="700" fill="#5A6675">{esc(unit)}</text>{"".join(o)}</svg>'
def line_svg(spec):
    parts=[p.strip() for p in spec.split('//')]; xs,ys=[x.strip() for x in parts[0].split('|')]; D=[(a.split('|')[0].strip(),float(a.split('|')[1])) for a in parts[1:]]
    W,H,l,r,t,b=780 if len(D)<7 else 900,412,100,18,88,92; vals=[v for _,v in D]; st,a0,b0=scale(min(vals),max(vals)); mx=st*b0; mn=st*a0
    n=len(D); X=lambda i:l+(W-l-r)*(i+.5)/n; Y=lambda v:H-b-(H-b-t)*(v-mn)/(mx-mn); o=[]
    for i in range(a0,b0+1):
        v=st*i; y=Y(v); o.append(f'<line x1="{l}" y1="{y:.0f}" x2="{W-r}" y2="{y:.0f}" stroke="#D9DFE5" stroke-width="{3 if i==0 else 2}"/><text x="{l-12}" y="{y+9:.0f}" direction="ltr" text-anchor="end" font-size="26" fill="#5A6675">{fnum(round(v,6))}</text>')
    o.append('<polyline fill="none" stroke="var(--g)" stroke-width="5" stroke-linejoin="round" points="'+' '.join(f'{X(i):.0f},{Y(v):.0f}' for i,(_,v) in enumerate(D))+'"/>')
    for i,(a,v) in enumerate(D): o.append(f'<circle cx="{X(i):.0f}" cy="{Y(v):.0f}" r="8" fill="var(--g-dark)"/><text x="{X(i):.0f}" y="{Y(v)-17:.0f}" text-anchor="middle" font-size="28" font-weight="700">{fnum(v)}</text><text x="{X(i):.0f}" y="{H-54}" text-anchor="middle" font-size="27">{esc(ar(a))}</text>')
    lab='؛ '.join(f'{a}: {fnum(v)}' for a,v in D)
    return f'<svg class="lxFig" viewBox="0 0 {W} {H}" role="img" aria-label="رسم بياني خطي: {esc(ys)} مع {esc(xs)}. {esc(ar(lab))}"><text x="{l}" y="28" text-anchor="end" direction="rtl" font-size="28" font-weight="700" fill="#5A6675">{esc(ys)}</text><text x="{(W+l)/2:.0f}" y="{H-12}" text-anchor="middle" font-size="27" font-weight="700" fill="#5A6675">{esc(xs)}</text>{"".join(o)}</svg>'
def table(spec):
    rows=[[c.strip() for c in r.split('|')] for r in spec.split('//')]
    return '<table class="lxTbl"><tr>'+''.join(f'<th>{rich(c)}</th>' for c in rows[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{rich(c)}</td>' for c in r)+'</tr>' for r in rows[1:])+'</table>'
def fig(f): return '' if not f else {'T':table,'B':bar_svg,'L':line_svg}[f[0]](f[1])

NAMES=[('سالم','فهد'),('خالد','ماجد'),('تركي','عمر'),('سعود','ياسر'),('راشد','بدر'),('ناصر','زياد')]
def avatar(k):
    c=['#C0392B','#0F4A3F'][k%2]
    return f'<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="31" fill="{["#FBEFE2","#E6F1EC"][k%2]}"/><path d="M14 58c2-11 9-15 18-15s16 4 18 15" fill="#fff" stroke="#C9D2DA" stroke-width="1.6"/><circle cx="32" cy="29" r="11.5" fill="#EDC19B"/><path d="M18 33c-1-15 5-22 14-22s15 7 14 22c0 7 1 11 3 14-5 0-8-2-8.500-6 1.500-4 1.500-9 .5-12.500-3-2.500-14-2.500-17 0-1 3.500-1 8.500.5 12.500C24 45 21 47 15 47c2-3 3-7 3-14z" fill="#fff" stroke="{c}" stroke-width="1.6" stroke-dasharray="{"2.600 2" if k%2==0 else "none"}"/><path d="M20 20c4-3 20-3 24 0" fill="none" stroke="#22282F" stroke-width="3"/><circle cx="28" cy="30" r="1.500" fill="#22282F"/><circle cx="36" cy="30" r="1.500" fill="#22282F"/><path d="M28 35.500c2.500 2 5.500 2 8 0" fill="none" stroke="#9A5B3C" stroke-width="1.700" stroke-linecap="round"/></svg>'

# ---------------------------------------------------------------- الشرائح
def head(tag,h,src): return f'<div class="head"><span class="tag">{tag}</span><h2>{h}</h2>'+(f'<span class="src">{src}</span>' if src else '')+'</div>'
def sl(kind,tag,h,src,body,core='',attrs=''): return f'<section class="slide lxS" data-lx="{kind}"{f" data-core={chr(34)}{core}{chr(34)}" if core else ""}{attrs}>{head(tag,h,src)}\n<div class="body">{body}</div></section>\n'
def lv(l): return f'<span class="lxLv {l}">{LV[l]}</span>'
VOC={'out':('نَوَاتِجُ التَّعَلُّمِ','كَيْفَ أَعْرِفُ أَنَّنِي تَعَلَّمْتُ؟'),}
def T(g,plain,vocal): return vocal if g<=2 else plain
def quiz_html(q,op,pos,cls='',tag=None):
    # سؤال الرسم البياني: الرسم في نصف والخيارات في نصف، فيكبر الرسم وتظهر أرقامه من آخر الفصل
    ch=bool(q["fig"]) and q["fig"][0] in 'BL'; fg=fig(q["fig"]); fg=f'<div class="lxFigW">{fg}</div>' if ch else fg
    return f'<div class="quiz lxQ{" lxSplit" if ch else ""}{cls}" data-right="{pos}" data-lv="{q["l"]}" data-o="{q["o"]}"><p class="q">{tag or lv(q["l"])}{rich(q["q"])}</p>{fg}<div class="opts">'+''.join(f'<button class="opt" type="button">{rich(o)}</button>' for o in op)+f'</div><div class="fb"></div><div class="why">{rich(q["w"])}</div></div>'
def recall(P):
    """لكل درس سؤالان من الدرسين السابقين له في الصف نفسه (استرجاع متباعد). السؤال لا يتكرر في درسين."""
    R={}; size=lambda q:len(strip(q['q']+''.join(q['op'])))
    for g in range(1,7):
        same=sorted([x for x in CAT if x['g']==g and x['id'] in P],key=lambda x:(x['t'],x['n'])); near={}; far={}
        for x in same:
            f=sorted([q for q in P[x['id']]['q'] if not q['fig']],key=size); a=[q for q in f if q['l']=='a'] or f; near[x['id']]=a[0]
            r=[q for q in f if q is not a[0]]; far[x['id']]=([q for q in r if q['l']=='r'] or r)[0]
        for j,x in enumerate(same): R[x['id']]=[(same[j-1],near[same[j-1]['id']])]*(j>0)+[(same[j-2],far[same[j-2]['id']])]*(j>1)
    return R
def recall_slide(c,items):
    if not items: return ''
    g=c['g']; h=''
    for i,(x,q) in enumerate(items):
        n=len(q['op']); right=q['op'][q['r']]; others=[o for k,o in enumerate(q['op']) if k!=q['r']]; pos=(int(c['id'])+i)%n
        h+=quiz_html(q,others[:pos]+[right]+others[pos:],pos,' lxPrev',f'<span class="lxFrom">{esc(strip(x["title"]) if g>2 else x["title"])}</span>')
    return sl('rev',T(g,'أسترجع','أَتَذَكَّرُ'),T(g,'ماذا أتذكّر مما تعلّمته سابقًا؟','مَاذَا أَتَذَكَّرُ؟'),T(g,'قبل أن نبدأ','قَبْلَ أَنْ نَبْدَأَ'),h,'o')
def slides_for(c,p):
    g=c['g']; rnd=random.Random(int(c['id'])*7+3); K={'q':[]}
    K['out']=(sl('out',T(g,'نواتج التعلم','نَوَاتِجُ التَّعَلُّمِ'),T(g,'كيف أعرف أنني تعلّمت؟','كَيْفَ أَعْرِفُ أَنَّنِي تَعَلَّمْتُ؟'),T(g,'معايير النجاح','مَعَايِيرُ النَّجَاحِ'),
        '<ol class="lxOut">'+''.join(f'<li data-l="{l}">{lv(l)}<p>{rich(t)}</p></li>' for l,t in p['out'])+'</ol><p class="lxTip">'+T(g,'في نهاية الدرس أقيس نفسي على هذه النواتج في شريحة «نتيجتي».','فِي نِهَايَةِ الدَّرْسِ أَقِيسُ نَفْسِي فِي شَرِيحَةِ «نَتِيجَتِي».')+'</p>','o'))
    a,b=NAMES[int(c['id'])%len(NAMES)]; w,r,x,chk=p['mis']; two=[(a,w,0),(b,r,1)]
    if rnd.random()<.5: two=[(a,r,1),(b,w,0)]
    K['mis']=(sl('mis',T(g,'خطأ شائع','خَطَأٌ شَائِعٌ'),T(g,'من المصيب؟','مَنِ الْمُصِيبُ؟'),T(g,'أناقش وأقدّم دليلي','أُنَاقِشُ'),
        f'<p class="lxAsk">{T(g,"أختار الرأي الذي أوافقه، وأذكر دليلي قبل أن أضغط عليه.","أَخْتَارُ الرَّأْيَ الصَّحِيحَ، وَأَقُولُ لِمَاذَا.")}</p><div class="lxTalk">'+''.join(f'<button type="button" class="lxSay" data-ok="{ok}"><span class="who">{avatar(k)}{n}</span><span class="say">«{rich(t)}»</span></button>' for k,(n,t,ok) in enumerate(two))+
        f'</div><div class="lxWhy" role="status"><p><b>{T(g,"التفسير العلمي","التَّفْسِيرُ")}:</b> {rich(x)}</p><p><b>{T(g,"كيف نتحقق؟","كَيْفَ نَتَأَكَّدُ؟")}</b> {rich(chk)}</p></div>','p'))
    qs=[]
    for i,q in enumerate(p['q']):
        # موضع الإجابة الصحيحة في الملف متوازن بين الخيارات، ثم يُخلط عند العرض
        n=len(q['op']); right=q['op'][q['r']]; others=[o for k,o in enumerate(q['op']) if k!=q['r']]; pos=(int(c['id'])+i*2+int(c['id'])//100)%n; op=others[:pos]+[right]+others[pos:]
        qs.append((q,quiz_html(q,op,pos)))
    i=0;nq=len(qs);k=0
    while i<nq:
        q,h=qs[i]; grp=[h]; j=i+1
        if not q['fig'] and j<nq and not qs[j][0]['fig'] and len(strip(q['q']+''.join(q['op'])+qs[j][0]['q']+''.join(qs[j][0]['op'])))<(330 if g>2 else 170): grp.append(qs[j][1]); j+=1
        ttl=(T(g,'أطبّق ما تعلّمت','أُطَبِّقُ مَا تَعَلَّمْتُ') if q['l']!='r' else T(g,'أستدلّ وأفسّر','أُفَكِّرُ وَأُفَسِّرُ'))
        src=(f'سؤال {ar(i+1)}' if len(grp)==1 else f'سؤال {ar(i+1)} و{ar(i+2)}')+f' من {ar(nq)}'
        K['q'].append(sl('q',T(g,'أطبّق وأستدل','أُطَبِّقُ'),ttl,src,''.join(grp),'p' if k<2 else '')); i=j; k+=1
    K['up']=(sl('up',T(g,'تحدٍّ','تَحَدٍّ'),T(g,'أفكّر كالعلماء','أُفَكِّرُ كَالْعُلَمَاءِ'),T(g,'إثراء للمتمكّنين','إِثْرَاءٌ'),f'<div class="qa"><p class="q">{rich(p["up"][0])}</p><button class="ansBtn" type="button">إظهار الإجابة</button><div class="ans"><span class="lbl">{T(g,"إجابة مقترحة","إِجَابَةٌ مُقْتَرَحَةٌ")}</span>{rich(p["up"][1])}</div></div>'))
    K['res']=(sl('res',T(g,'نتيجتي','نَتِيجَتِي'),T(g,'أين أنا الآن؟ وما خطوتي التالية؟','أَيْنَ أَنَا الْآنَ؟'),T(g,'لا تُرسل إلى أحد','تَبْقَى فِي جِهَازِي'),'<div class="lxResBox" style="width:100%;display:flex;flex-direction:column;gap:18px"><div class="lxNext">أجب عن أسئلة التقويم وأسئلة التطبيق والاستدلال لتظهر نتيجتك هنا.</div></div>','c',f' data-fix="{html.escape(p["fix"],quote=True)}"'))
    K['home']=(sl('home',T(g,'للأسرة','لِلْأُسْرَةِ'),'اسألوا ابنكم وجرّبوا معه','امتداد التعلم في المنزل',f'<div class="lxHome"><div><h3>اسألوه</h3><p>• {rich(p["home"][0])}</p><p>• {rich(p["home"][1])}</p></div><div class="do"><h3>جرّبوا معًا</h3><p>{rich(p["home"][2])}</p></div></div><p class="lxTip">لا يلزم أن تعرفوا الإجابة: دعوه يشرح لكم، ثم اسألوه «كيف عرفت؟».</p>'))
    return K

# ---------------------------------------------------------------- مسار «حصة واحدة»
def split_slides(s):
    a=[m.start() for m in re.finditer(r'<section class="slide',s)]; e=s.index('<div id="prog">'); return a,e
def info(x):
    t=re.search(r'<span class="tag"[^>]*>(.*?)</span>',x,flags=re.S); h=re.search(r'<h2[^>]*>(.*?)</h2>',x,flags=re.S)
    return strip(t.group(1)) if t else '',strip(h.group(1)) if h else ''
def core_path(S):
    """S: قائمة نصوص الشرائح. يعيد {رقم الشريحة: المرحلة}؛ يختار وحدات كاملة (الشريحة وتوابعها) لا شرائح مبتورة."""
    I=[info(x) for x in S]; n=len(S); units=[]
    for i,(t,h) in enumerate(I):
        base=re.sub(r'\s*—\s*تابع.*$','',h)
        if units and units[-1]['t']==t and units[-1]['b']==base and 'تابع' in h: units[-1]['i'].append(i)
        else: units.append(dict(t=t,b=base,i=[i],x=S[i]))
    sel={}
    def take(pred,k,ph,maxlen=3,pref=None):
        c=[u for u in units if pred(u) and not any(i in sel for i in u['i']) and len(u['i'])<=maxlen]
        if pref: c=sorted(c,key=lambda u:(-pref(u),u['i'][0]))[:k]
        elif len(c)>k: c=[c[round(j*(len(c)-1)/(k-1))] for j in range(k)] if k>1 else [c[0]]
        for u in c:
            for i in u['i']: sel[i]=ph
        return c
    T=lambda *r:(lambda u:any(re.match(z,u['t']) for z in r))
    sel[0]='o'
    take(T('التهيئة','تمهيد','أنظر وأتساءل'),1,'o',2); take(T('المفردات','مفردات الدرس'),1,'o',2)
    KN=re.compile('الأهداف|أهداف|موقع|التهيئة|تمهيد|أنظر|معرفة سابقة|المعرفة|المفردات|مفردات|الفكرة|مهارة|افتتاحية|أستكشف|نشاط|السلامة|أستخلص|إجابة|محاكاة|أقرأ|سؤال|أختبر|مراجعة|الملخص|ملخص|خريطة|المطويات|تدريب|تقويم|أفكر|كتابة|قراءة|العلوم|نموذج|التقويم|بطاق|إثراء|التركيز|أعمل|نواتج|آية|حديث|من السنة|^$')
    first=next((i for i,(t,h) in enumerate(I) if re.match('الشرح|شرح',t)),6); last=next((i for i,(t,h) in enumerate(I) if i>first and re.match('ملخص|الملخص|تقويم ختامي|خريطة',t)),n-1)
    ex=lambda u:re.match('الشرح|شرح',u['t']) is not None or (not KN.search(u['t']) and first-3<=u['i'][0]<last)
    avail=[u for u in units if ex(u) and len(u['i'])<=2]
    if not take(T('أستكشف','نشاط استقصائي','نشاط الاستكشاف'),1,'e',2,lambda u:('خطوات' in u['b'])*1):
        u=next((u for u in units if re.match('أستكشف|نشاط ا',u['t'])),None)
        if u:
            for i in u['i'][:2]: sel[i]='e'
    cx=take(ex,6 if len(avail)>=6 else len(avail),'x',2)
    take(lambda u:'class="sim"' in u['x'] or 'type="range"' in u['x'] or re.match('محاكاة',u['b']) is not None,1,'x',1)
    cr=take(T('أقرأ الشكل','أقرأ الصورة','سؤال من الكتاب'),1,'x',2)
    ch=take(T('أختبر نفسي'),1,'p',2)
    if not take(T('الملخص','ملخص'),1,'c',1): take(lambda u:re.match('مراجعة الدرس|خريطة',u['t']) is not None and ('ملخص' in u['b'] or 'خريطة' in u['t']),1,'c',1)
    take(T('تقويم ختامي'),1,'p',2); take(T('بطاقة الخروج','بطاقة خروج'),1,'c',1); sel[n-1]='c'
    # لا يزيد المسار على ما تتسع له حصة: عشرون شريحة تقريبًا مع شرائح النواتج والأسئلة
    LIM=15; drop=lambda u:[sel.pop(i,None) for i in u['i']]
    if len(sel)>LIM and cr: drop(cr[0])
    if len(sel)>LIM and ch: drop(ch[0])
    k=1
    while len(sel)>LIM and len(cx)>4: u=max(cx[1:-1],key=lambda z:(len(z['i']),z['i'][0]*(-1)**k)); drop(u); cx.remove(u); k+=1
    while len(sel)>LIM and len(cx)>3 and any(len(u['i'])>1 for u in cx): u=next(u for u in cx if len(u['i'])>1); drop(u); cx.remove(u)
    return sel

# ---------------------------------------------------------------- التعديلات على الدروس
def patch(s,old,new,where,n=1):
    if new in s and (old not in s or old in new): return s
    if s.count(old)!=n: raise SystemExit(f'{where}: المتوقع {n}، والموجود {s.count(old)}: {old[:70]}')
    return s.replace(old,new)
JS=[("function next(){ show(i+1); }","function next(){ show(window.LX&&LX.step?LX.step(i,1):i+1); }"),
    ("function prev(){ show(i-1); }","function prev(){ show(window.LX&&LX.step?LX.step(i,-1):i-1); }"),
    ("    document.getElementById('bNext').disabled = (i === total-1);\n  }\n  function next()","    document.getElementById('bNext').disabled = (i === total-1);\n    if(window.LX&&LX.onShow) LX.onShow(i);\n  }\n  function next()"),
    ("  fit();\n  show(0);\n})();","  fit();\n  show(0);\n  window.LXnav={show:show,index:function(){return i;},total:total,slides:slides};\n})();"),
    ("var D = cfg.data, i = 0, ok = 0, left = cfg.sec || 60, run = false, iv = null;","var D = cfg.data, i = 0, ok = 0, left = cfg.sec || 60, run = false, iv = null;\n    function mix(){ D = cfg.data.map(function(d){ var x=d[1].map(function(_,k){return k;}); for(var a=x.length-1;a>0;a--){ var b=Math.floor(Math.random()*(a+1)),t=x[a]; x[a]=x[b]; x[b]=t; } return [d[0], x.map(function(k){return d[1][k];}), x.indexOf(d[2])]; }); }"),
    ("st.addEventListener('click', function(){\n      i = 0; ok = 0;","st.addEventListener('click', function(){\n      mix(); i = 0; ok = 0;")]
sys.path.insert(0,HERE); from fixes import FIX,NOTES,ALL; from icons import fix_icons; import crowd
def domain(c):
    g,t,u,ti=c['g'],c['t'],strip(c['unit']),strip(c['title'])
    if c['n']==0: return ('الممارسات العلمية','الاستقصاء والتصميم')
    if u in('أرضنا','الأرض ومواردها'): return ('علوم الأرض والفضاء','نظام الأرض')
    if u=='الفضاء': return ('علوم الأرض والفضاء','الكون والنظام الشمسي')
    if u.startswith('الطقس'): return ('علوم الأرض والفضاء','نظام الأرض')
    if u=='الأنظمة البيئية ومواردها' and ti in('التربة','حماية الموارد'): return ('علوم الأرض والفضاء','نظام الأرض')
    if t==1:
        if 'الوراثة' in ti: return ('علوم الحياة','الوراثة')
        if re.search('بيئ|موطن|مواطن|سلاسل|السلاسل|الموطن|أماكن العيش|الصحاري|الغابات|التكيف|العلاقات',ti+u): return ('علوم الحياة','الأنظمة البيئية وتفاعلاتها')
        if re.search('تصنيف|أنواع|مجموعات|اللافقارية|الفقارية',ti): return ('علوم الحياة','تنظيم المخلوقات الحية وتنوعها')
        return ('علوم الحياة','تركيب المخلوقات الحية ووظائفها')
    if u=='المادة': return ('العلوم الفيزيائية','المادة وتفاعلاتها')
    if re.search('الصوت|الضوء',ti): return ('العلوم الفيزيائية','الأمواج والاهتزازات')
    if re.search('الكهرباء|المغناطيس',ti): return ('العلوم الفيزيائية','الكهرباء والمغناطيسية')
    if re.search('الطاقة|الحرارة',ti): return ('العلوم الفيزيائية','الطاقة')
    return ('العلوم الفيزيائية','الحركة والقوى')
def rel(frm,to): return quote(os.path.relpath(to,os.path.dirname(frm)).replace(os.sep,'/'))
SRC={}
def sources():
    """الدروس الأصلية قبل أي إضافة."""
    if not SRC:
        with tarfile.open(os.path.join(HERE,'base.tar.xz'),'r:xz') as t:
            for m in t.getmembers():
                if m.isfile() and m.name.endswith('.html'): SRC[m.name]=t.extractfile(m).read().decode('utf-8')
    return SRC
def cut(s): a,e=split_slides(s); return [s[a[k]:(a[k+1] if k+1<len(a) else e)] for k in range(len(a))],a[0],e
def prepare(c):
    """نص الدرس بعد التصحيحات والأيقونات وقبل الترتيب."""
    s=sources()[c['href']]; w=c['id']
    for a,b in JS:
        if c['n'] or a in s: s=patch(s,a,b,w)
    for x in FIX.get(w,[]): s=patch(s,x[0],x[1],w,*x[2:])
    for a,b in ALL: s=s.replace(a,b)
    s=fix_icons(s,w)
    s=re.sub(r'(<span class="se-node-index">)(\d+)(</span>)',lambda m:m.group(1)+ar(m.group(2))+m.group(3),s)
    # علامات اقتباس غير متطابقة كانت تُلغي حجم الخط فتظهر الفقرة صغيرة جدًّا
    s=re.sub(r'class="(t(?: muted)?)\' style=\'([^"\'<>]*)"',r'class="\1" style="\2"',s)
    s=s.replace('content="width=device-width, initial-scale=1.0, user-scalable=no"','content="width=device-width, initial-scale=1, viewport-fit=cover"')
    s=s.replace('font-family:"Sakkal Majalla","Segoe UI","Tahoma","Arial"','font-family:"Sakkal Majalla","Lesson Fit","Segoe UI","Tahoma","Arial"')
    s=re.sub(r'assets/present/present\.(css|js)\?v=\d+',r'assets/present/present.\1?v='+VER,s)
    for anchor,note in NOTES.get(w,[]):
        k=s.index(anchor); e=s.index('</div></section>',k); s=s[:e]+f'<p class="lxNote"><b>ملاحظة المعلّم:</b> {note}</p>'+s[e:]
    return crowd.relieve(s,cut,w)
def context(P,BK):
    """ما يحتاج إليه ترتيب الحصص من بقية الدروس: المفردات، وكلمات الشرح، وصفحات الكتاب، والمطابقات اليدوية."""
    import ses,book
    PG=json.load(open(os.path.join(HERE,'pages.json'),encoding='utf-8')); TXT={}; INF={}; X={}
    for c in CAT: TXT[c['id']]=prepare(c); INF[c['id']]=ses.slide_info(cut(TXT[c['id']])[0])
    ov={}; f=os.path.join(HERE,'exits.txt')
    if os.path.exists(f):
        for l in open(f,encoding='utf-8'):
            l=l.split('#')[0].split()
            if l: ov[l[0]]=([int(x)-1 for x in l[1].split(',') if x!='-'],[int(x)-1 for x in l[2].split(',') if x!='-'])
    V={i:[x for x in ses.vocab(I)] for i,I in INF.items()}
    WD={i:set(w for s in I if s['r'] in('exp','fig','explore','vocab','review') for w in ses.words(s['x'])) for i,I in INF.items()}
    for c in CAT:
        w=c['id']; ch=sorted([x for x in CAT if (x['g'],x['t'],x['chapter'])==(c['g'],c['t'],c['chapter'])],key=lambda x:x['n']); same=sorted([x for x in CAT if (x['g'],x['t'])==(c['g'],c['t'])],key=lambda x:(abs(x['n']-c['n']),x['n']))
        r=BK['R'].get(w); L=BK['L'].get(w); rp=book.pages(r['p']) if r else []
        X[w]=dict(pg=PG[w],last=ch[-1] is c,rng=[PG[x['id']] for x in ch],WL=[WD[x['id']] for x in ch],rvp=(PG[w][1],PG[w][1]),ov=ov,names={s['n']:book.R(s['t']) for s in L['ses']} if L else {},short={s['n']:book.R(s['sh']) for s in L['ses'] if s['sh']} if L else {},pool=[t for x in same if x is not c for _,t,_ in V[x['id']]],chvoc=[v for x in ch for v in V[x['id']]],
            big=book.R(r['G'][0]) if r and r['G'] else '',rp=rp,rres=book.result(c,[[x['title'],rel(c['href'],x['href'])] for x in ch]))
    return TXT,INF,X
def cover_nav(x,g,n,short={}):
    import ses
    b=''.join(f'<button type="button" data-goh="{k}"><b>{ses.T(g,"الحصة ","الْحِصَّةُ ")+ar(k) if k<5 else ses.T(g,*ses.SES[5])}</b><span>{(short.get(k) or ses.T(g,*ses.SHORT[k])) if k<5 else ses.T(g,"مع نموذج اختبار","مَعَ أَسْئِلَةٍ")}</span></button>' for k in range(1,n+1))
    return re.sub(r'\s*</div>\s*</section>\s*$',f'\n<nav class="lxHs" aria-label="حصص الدرس">{b}</nav></div></section>\n',x)
def build_lesson(c,p,rv,BK,TXT,X):
    import ses,book
    f=os.path.join(ROOT,c['href']); s=TXT[c['id']]; w=c['id']; g=c['g']
    depth=c['href'].count('/'); root='../'*depth; i=CAT.index(c)
    same=[x for x in CAT if x['g']==c['g']]; same.sort(key=lambda x:(x['t'],x['n'])); j=same.index(c)
    prv=same[j-1] if j else None; nxt=same[j+1] if j+1<len(same) else None
    gdir=c['href'].split('/')[1 if c['t']==2 else 0]; gidx=('term2/' if c['t']==2 else '')+gdir+'/index.html'
    # الشرائح على أربع حصص
    lx=slides_for(c,p); lx['rev']=recall_slide(c,rv) if rv else ''; S,a,e=cut(s); core=core_path(S)
    S=[re.sub(r'^<section class="(slide[^"]*)"',lambda mm:f'<section class="{mm.group(1)}" data-core="{core[k]}"',x,count=1) if k in core else x for k,x in enumerate(S)]
    bk=dict(O=[book.opener(c,BK['O'][w],CAT)] if w in BK['O'] else [],S=[book.safety(c,BK['S'][w])] if w in BK['S'] else [],X=[book.extra(c,x) for x in BK['X'].get(w,[])],R=[book.review(c,BK['R'][w])] if w in BK['R'] else [])
    out,meta=ses.arrange(c,ses.slide_info(S),lx,bk,X[w]); out[0]=(1,cover_nav(out[0][1],g,meta['n'],X[w]['short'])); s=s[:a]+''.join(x for _,x in out)+s[e:]
    s=s.replace('<div id="prog">','<div id="tPanel"></div><div id="prog">',1)
    # الرأس
    ti=c['title']; gl='الصف '+GN[c['g']]; tl='الفصل الدراسي '+TN[c['t']]; short=BASE+c['id']+'/'
    desc=(f'درس تفاعلي في علوم {gl} الابتدائي: شرح ومحاكاة وأسئلة تطبيق واستدلال مع نتيجة فورية.' if p else f'درس تفاعلي في علوم {gl} الابتدائي.')
    og=f'''<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0F4A3F">
<link rel="canonical" href="{BASE+quote(c['href'])}">
<meta property="og:type" content="article"><meta property="og:locale" content="ar_SA"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(strip(ti))} — علوم {gl}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}assets/share/g{c['g']}t{c['t']}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="{short}">
<link rel="icon" href="{root}assets/icons/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}assets/icons/icon-180.png"><link rel="manifest" href="{root}manifest.webmanifest">
<link rel="stylesheet" href="{root}assets/learn/learn.css?v={VER}">
'''
    s=s.replace('</head>',og+'</head>',1)
    data=dict(site=SITE,id=c['id'],g=c['g'],gn=GN[c['g']],gl=gl,tl=tl,title=strip(ti),unit=strip(c['unit'])+' › '+strip(c['chapter']),root=root,home=root+'index.html',grade=rel(c['href'],gidx),short=short,qr=root+c['id']+'/qr.svg',prev=[strip(prv['title']),rel(c['href'],prv['href'])] if prv else None,next=[strip(nxt['title']),rel(c['href'],nxt['href'])] if nxt else None,ses=[[k,(strip(X[w]['names'].get(k,'')) or ses.NAME[k][0]),strip(ses.ptxt(meta['p'].get(k),g))] for k in range(1,meta['n']+1)])
    pj=re.search(r'<script src="[^"]*assets/present/present\.js\?v=\d+"></script>',s)
    if not pj: raise SystemExit(w+': لم أجد ملف العرض')
    s=s[:pj.start()]+'<script type="application/json" id="lx-data">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>\n'+s[pj.start():pj.end()]+f'\n<script src="{root}assets/learn/learn.js?v={VER}"></script>\n'+s[pj.end():].lstrip('\n')
    os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w',encoding='utf-8').write(s); return meta
def short_page(c):
    d=os.path.join(ROOT,c['id']); os.makedirs(d,exist_ok=True); to='../'+quote(c['href']); gl='الصف '+GN[c['g']]; t=strip(c['title'])
    desc=f'درس تفاعلي في علوم {gl} الابتدائي، {"الفصل الدراسي "+TN[c["t"]]}. إعداد: نايف المطيري.'
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(t)} — علوم {gl}</title><meta name="description" content="{esc(desc)}"><meta property="og:type" content="article"><meta property="og:locale" content="ar_SA"><meta property="og:site_name" content="{SITE}"><meta property="og:title" content="{esc(t)} — علوم {gl}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{BASE}assets/share/g{c['g']}t{c['t']}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="{BASE+c['id']}/"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{BASE+quote(c['href'])}"><meta http-equiv="refresh" content="0; url={to}"><script>location.replace("{to}"+location.hash)</script><style>body{{font:700 20px/2 Tahoma,sans-serif;text-align:center;padding:18vh 20px;background:#0F4A3F;color:#fff}}a{{color:#E3CB92}}</style></head>
<body><p>{esc(t)}</p><p><a href="{to}">افتح الدرس</a></p></body></html>''')
    import segno
    segno.make(BASE+c['id']+'/',error='m').save(os.path.join(d,'qr.svg'),scale=8,border=2,dark='#0F4A3F',light='#ffffff',xmldecl=False,svgns=True,nl=False)
if __name__=='__main__':
    import book
    P=parse_packs(); miss=[c['id'] for c in CAT if c['id'] not in P]; RV=recall(P); BK=book.parse()
    if miss: raise SystemExit('دروس بلا حزمة: '+' '.join(miss))
    for i,L in BK['L'].items():   # دروس «أعمل كالعلماء»: رأس الصفحة من درس في الصف نفسه، والسكربت العام من درس بلا محاكاة خاصة
        c=BY[i]; tp=BY[i[0]+'101']; sources()[c['href']]=book.lesson_html(c,L,sources()[tp['href']],GN[c['g']])
    TXT,INF,X=context(P,BK); LOG=[]
    for c in CAT:
        if ONLY and c['id'] not in ONLY: continue
        m=build_lesson(c,P[c['id']],RV.get(c['id']),BK,TXT,X); short_page(c); LOG.append((c['id'],m))
    if os.environ.get('SESLOG'): json.dump(LOG,open(os.environ['SESLOG'],'w'),ensure_ascii=False)
    print('دروس بُنيت:',len(ONLY or CAT),'| حزم:',len(P),'| حصص:',sum(m['n'] for _,m in LOG))

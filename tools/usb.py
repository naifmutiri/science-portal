#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينشئ نسخة قصيرة المسارات تعمل من القرص أو الفلاش بلا إنترنت (مسارات الموقع الأصلية أطول مما يقبله ويندوز أحيانًا).
الاستعمال: python3 tools/usb.py <جذر الموقع> <مجلد الناتج>"""
import re,os,sys,json,shutil,html,posixpath
from urllib.parse import quote,unquote
R,OUT=[os.path.abspath(x) for x in sys.argv[1:3]]; CAT=json.load(open(os.path.join(R,'tools','catalog.json'),encoding='utf-8')) if os.path.exists(os.path.join(R,'tools','catalog.json')) else json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'catalog.json'),encoding='utf-8'))
M={c['href']:f"d/{c['id']}.html" for c in CAT}
for c in CAT: M[('term2/' if c['t']==2 else '')+c['href'].split('/')[1 if c['t']==2 else 0]+'/index.html']=f"s{c['g']}{c['t']}.html"
def mp(p): return M.get(p,p)
def conv(u,old,new):
    """يحوّل رابطًا نسبيًّا في الصفحة old إلى ما يقابله في الصفحة new."""
    v=html.unescape(u)
    if re.match(r'([a-z][a-z0-9+.-]*:|//|#)',v,flags=re.I) or not v: return u
    m=re.match(r'([^?#]*)(.*)$',v,flags=re.S); p,tail=m.groups()
    if not p: return u
    t=posixpath.normpath(posixpath.join(posixpath.dirname(old),unquote(p))); 
    if p.endswith('/') : t+='/index.html'
    t=mp(t); r=posixpath.relpath(t,posixpath.dirname(new) or '.'); return html.escape(quote(r)+tail,quote=True)
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT); n=0
for d,ds,fs in os.walk(R):
    ds[:]=[x for x in ds if x not in('.git','tools','.github')]
    for f in fs:
        old=os.path.relpath(os.path.join(d,f),R).replace(os.sep,'/')
        if f in('.nojekyll','README.md','sw.js','404.html') or re.match(r'\d{4}/index\.html$',old): continue
        new=mp(old); o=os.path.join(OUT,new); os.makedirs(os.path.dirname(o),exist_ok=True)
        if not f.endswith('.html') and not re.search(r'(bank/data/g\d\.js|assets/learn/lessons\.js)$',old): shutil.copyfile(os.path.join(d,f),o); continue
        s=open(os.path.join(d,f),encoding='utf-8').read()
        if f.endswith('.html'):
            parts=re.split(r'(<script(?![^>]*\bsrc=)[^>]*>.*?</script>)',s,flags=re.S)
            for i in range(0,len(parts),2): parts[i]=re.sub(r'\b(href|src)="([^"]*)"',lambda m:f'{m.group(1)}="{conv(m.group(2),old,new)}"',parts[i])
            s=''.join(parts)
            def data(m):
                j=json.loads(m.group(2).replace('<\\/','</')); g=lambda u:unquote(html.unescape(conv(u,old,new)))
                j['root']='../'*new.count('/')
                for k in('home','grade','qr'): j[k]=g(j[k])
                for k in('prev','next'):
                    if j[k]: j[k][1]=quote(g(j[k][1]))
                return m.group(1)+json.dumps(j,ensure_ascii=False).replace('</','<\\/')+m.group(3)
            s=re.sub(r'(<script type="application/json" id="lx-data">)(.*?)(</script>)',data,s,flags=re.S)
            dep='../'*new.count('/'); s=re.sub(r'(<body id="top" data-root=")[^"]*"',lambda m:m.group(1)+dep+'"',s)
        else:
            for a,b in M.items(): s=s.replace('"'+a+'"','"'+b+'"')
        open(o,'w',encoding='utf-8').write(s); n+=1
open(os.path.join(OUT,'اقرأني.txt'),'w',encoding='utf-8-sig').write('بوابة العلوم بالإثراءات التعليمية — نسخة تعمل بلا إنترنت\r\n\r\nافتح الملف index.html في متصفح كروم أو إيدج.\r\nانسخ المجلد كاملًا إلى الفلاش، ولا تنقل ملفًا واحدًا وحده.\r\nلا تتحدّث هذه النسخة تلقائيًّا. أحدث نسخة دائمًا على: https://naifmutiri.github.io/science-portal/\r\n\r\nإعداد: نايف المطيري\r\n')
print('صفحات:',n)

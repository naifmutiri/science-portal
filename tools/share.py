#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينشئ صور المعاينة (1200×630) والأيقونات. يحتاج إلى Playwright، ويُشغَّل عند تغيير الهوية فقط.
الاستعمال: python3 tools/share.py <مجلد assets>"""
import sys,os,json,asyncio,base64
from playwright.async_api import async_playwright
A=os.path.abspath(sys.argv[1]); HERE=os.path.dirname(os.path.abspath(__file__)); CAT=json.load(open(os.path.join(HERE,'catalog.json'),encoding='utf-8'))
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'); GN=['','الأول','الثاني','الثالث','الرابع','الخامس','السادس']; TN=['','الأول','الثاني']
COL={1:'#B79AD0',2:'#EE857E',3:'#F0B153',4:'#93CB55',5:'#6CC4B4',6:'#C9A873'}
b=lambda p,m:'data:%s;base64,%s'%(m,base64.b64encode(open(os.path.join(A,p),'rb').read()).decode())
F=b('cairo-arabic.woff2','font/woff2'); L=b('cairo-latin.woff2','font/woff2'); G=b('science-globe.webp','image/webp')
def cnt(n): return (f'{n} درسًا').translate(AR)
def page(kick,title,sub,foot,num,col): return f'''<html dir="rtl"><style>@font-face{{font-family:C;src:url({F});font-weight:400 900;unicode-range:U+0600-06FF,U+200C-200F}}@font-face{{font-family:C;src:url({L});font-weight:400 900;unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#05231F;font-family:C;color:#fff;position:relative;overflow:hidden}}
.g{{position:absolute;left:0;top:0;height:630px;width:760px;object-fit:cover;object-position:27% 55%;-webkit-mask-image:linear-gradient(to right,#000 45%,transparent 100%)}}
.v{{position:absolute;inset:0;background:linear-gradient(to top,#05231Fcc,transparent 38%),linear-gradient(to left,#05231F 38%,#05231f66 70%,transparent)}}
.f{{position:absolute;inset:22px;border:2px solid #D2B77966;border-radius:22px}}
.t{{position:absolute;right:74px;top:0;bottom:0;width:760px;display:flex;flex-direction:column;justify-content:center;gap:12px}}
.k{{color:#E3CB92;font-size:30px;font-weight:600;display:flex;align-items:center;gap:16px}}.k::before{{content:"";width:46px;height:3px;background:{col}}}
h1{{font-size:74px;font-weight:800;line-height:1.42;letter-spacing:-1px}}h1 b{{color:{col};font-weight:800}}
h1 small{{display:block;font-size:44px;font-weight:600;letter-spacing:0;line-height:1.5}}
.s{{font-size:33px;color:#D9E5DE;line-height:1.7}}
.b{{margin-top:16px;font-size:27px;color:#BFD0C6}}.b b{{color:#E3CB92}}
.n{{position:absolute;left:64px;bottom:44px;font:400 150px/1 Georgia,serif;color:{col};opacity:.95;direction:ltr;text-shadow:0 6px 30px #000}}</style><body><img class="g" src="{G}"><div class="v"></div><div class="f"></div><div class="t"><div class="k">{kick}</div><h1>{title}</h1><div class="s">{sub}</div><div class="b">{foot}</div></div>{f'<div class="n">{num}</div>' if num else ''}</body></html>'''
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(); pg=await br.new_page(viewport={'width':1200,'height':630}); os.makedirs(A+'/share',exist_ok=True)
        FT='بوابة العلوم — إعداد: <b>نايف المطيري</b>'
        J=[('portal',page('المرحلة الابتدائية','بوابة <b>العلوم</b><small>بالإثراءات التعليمية</small>',cnt(len(CAT))+' تفاعليًا للصفوف الستة،<br>للفصلين الدراسيين الأول والثاني','إعداد: <b>نايف المطيري</b>','','#E3CB92')),('bank',page('تدريب واختبارات وأوراق عمل','بنك <b>الأسئلة</b>','معرفة وتطبيق واستدلال،<br>مع التفسير ونتيجة فورية',FT,'','#E3CB92'))]
        for g in range(1,7):
            for t in (1,2):
                n=sum(c['g']==g and c['t']==t for c in CAT); J.append((f'g{g}t{t}',page('الفصل الدراسي '+TN[t],f'علوم الصف <b>{GN[g]}</b><br>الابتدائي',cnt(n)+': شرح ومحاكاة وأسئلة<br>تطبيق واستدلال بنتيجة فورية',FT,'0%d'%g,COL[g])))
        for n,h in J:
            await pg.set_content(h); await pg.evaluate("document.fonts.ready.then(()=>1)"); await pg.wait_for_timeout(120); await pg.screenshot(path=f'{A}/share/{n}.jpg',type='jpeg',quality=80)
        svg=open(A+'/icons/icon.svg',encoding='utf-8').read()
        for s in (180,192,512):
            await pg.set_viewport_size({'width':s,'height':s}); x=svg.replace('rx="112"','rx="0"') if s==180 else svg
            await pg.set_content(f'<style>*{{margin:0}}svg{{width:{s}px;height:{s}px;display:block}}</style>'+x); await pg.screenshot(path=f'{A}/icons/icon-{s}.png',omit_background=True)
        # أيقونة قابلة للقصّ في أندرويد: الرسم داخل المنطقة الآمنة
        await pg.set_viewport_size({'width':512,'height':512}); x=svg.replace('rx="112"','rx="0"').replace('<rect x="22"','<rect opacity="0" x="22"'); i=x.index('<g fill="none"'); x=x[:i]+'<g transform="translate(66 66) scale(.742)">'+x[i:].replace('</svg>','</g></svg>')
        await pg.set_content('<style>*{margin:0}svg{width:512px;height:512px;display:block}</style>'+x); await pg.screenshot(path=f'{A}/icons/icon-mask.png')
        await br.close()
    from PIL import Image
    for n in('180','192','512','mask'):
        f=f'{A}/icons/icon-{n}.png'; Image.open(f).convert('RGBA').quantize(96,method=Image.Quantize.FASTOCTREE).save(f,optimize=True)
asyncio.run(main())

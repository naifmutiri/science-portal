# -*- coding: utf-8 -*-
"""هياكل صفحتي «بنك الأسئلة» و«صفحة المعلم» وصفحة الخطأ."""
def bank_main(SVG,I): return f'''
  <div class="collection"><div class="shell">
    <noscript><p class="notice">تحتاج هذه الصفحة إلى تشغيل جافاسكربت في المتصفح.</p></noscript>
    <section id="setup" class="bank-setup" aria-label="إعداد التدريب">
      <div class="bank-form">
        <fieldset><legend><span class="step">١</span>الصف الدراسي</legend><div class="chips" id="fG" role="radiogroup" aria-label="الصف الدراسي"></div></fieldset>
        <fieldset><legend><span class="step">٢</span>الفصل الدراسي</legend><div class="chips" id="fT" role="radiogroup" aria-label="الفصل الدراسي"></div></fieldset>
        <fieldset><legend><span class="step">٣</span>الدروس</legend><div class="pick-tools"><button type="button" id="pAll">تحديد الكل</button><button type="button" id="pNone">إلغاء التحديد</button></div><div id="fL" class="pick-list"><p class="notice">اختر الصف أولًا لتظهر دروسه.</p></div></fieldset>
        <fieldset><legend><span class="step">٤</span>المستويات وعدد الأسئلة</legend><div class="chips" id="fV" aria-label="المستويات"></div><div class="chips" id="fN" role="radiogroup" aria-label="عدد الأسئلة"></div>
          <label class="check"><input type="checkbox" id="fW" checked><span>توزيع الأسئلة على المستويات بنسب إطار TIMSS للصف الرابع: معرفة ٣٥٪، وتطبيق ٤٠٪، واستدلال ٢٥٪</span></label></fieldset>
      </div>
      <aside class="bank-side" aria-label="ملخص الاختيار"><div class="side-card"><p class="side-kick">اختياري</p><p class="side-main" id="sMain">لم يُحدَّد الصف بعد</p><div id="sBars"></div>
        <div class="side-actions"><button type="button" class="btn" id="goTrain">أبدأ التدريب<small>يظهر التفسير بعد كل سؤال</small></button><button type="button" class="btn alt" id="goTest">أبدأ الاختبار<small>تظهر النتيجة في النهاية</small></button><button type="button" class="btn line" id="goPaper">{SVG(I['print'])}<span>ورقة اختبار مطبوعة<small>للمعلم: نماذج ومفتاح إجابة</small></span></button></div></div>
        <div class="side-card" id="hist" hidden></div></aside>
    </section>
    <div class="quick" id="quick"><button type="button" class="btn" id="qTrain">أبدأ التدريب</button><button type="button" class="btn alt" id="qTest">أبدأ الاختبار</button></div>
    <section id="run" class="run" aria-label="الأسئلة" hidden></section>
    <section id="done" class="done" aria-label="النتيجة" hidden></section>
    <section id="paper" class="paper" aria-label="ورقة الاختبار" hidden></section>
  </div></div>
'''
def teacher_main(SVG,I): return f'''
  <div class="collection"><div class="shell">
    <nav class="t-tabs" aria-label="أقسام صفحة المعلم"><a href="#outcomes">{SVG(I['layers'])}نواتج التعلم</a><a href="#cards">{SVG(I['qr'])}بطاقات الرموز</a><a href="#record">{SVG(I['grid'])}سجل الإتقان</a><a href="../bank/index.html">{SVG(I['quiz'])}أوراق الاختبار</a><a href="#guide">{SVG(I['teach'])}دليل العرض</a><a href="#offline">{SVG(I['down'])}بلا إنترنت</a></nav>
    <div class="t-pick noprint" id="tPick"><div class="chips" id="tG" role="radiogroup" aria-label="الصف الدراسي"></div><div class="chips" id="tT" role="radiogroup" aria-label="الفصل الدراسي"></div></div>
    <section class="t-sec" id="outcomes" aria-labelledby="h-out"><div class="t-head"><div><h2 id="h-out">مصفوفة نواتج التعلم</h2><p id="outSub"></p></div><button type="button" class="btn line" data-print="outcomes">{SVG(I['print'])}<span>طباعة المصفوفة</span></button></div><div class="t-scroll" id="outTable"></div><p class="t-note">صيغت النواتج من أهداف الدروس في ثلاثة مستويات: معرفة وتطبيق واستدلال. وتصنيف المجالات للاسترشاد من إعداد المعلم، وليس ترميزًا رسميًّا.</p></section>
    <section class="t-sec" id="cards" aria-labelledby="h-qr"><div class="t-head"><div><h2 id="h-qr">بطاقات رموز الدروس</h2><p>تُطبع وتُقص، وتوضع في الصف أو في دفتر الطالب. يمسح الطالب الرمز فيُفتح الدرس.</p></div><button type="button" class="btn line" data-print="cards">{SVG(I['print'])}<span>طباعة البطاقات</span></button></div><div class="qr-grid" id="qrGrid"></div></section>
    <section class="t-sec" id="record" aria-labelledby="h-rec"><div class="t-head"><div><h2 id="h-rec">سجل متابعة إتقان النواتج</h2><p>سجل ورقي لوحدة واحدة: صف لكل طالب، وعمود لكل ناتج. يُملأ بعد بطاقة الخروج أو شريحة «نتيجتي».</p></div><button type="button" class="btn line" data-print="record">{SVG(I['print'])}<span>طباعة السجل</span></button></div><div class="rec-set noprint"><label>الوحدة <select id="recU"></select></label><label>عدد الطلاب <input type="number" id="recN" min="5" max="45" value="30" inputmode="numeric"></label></div><div class="t-scroll" id="recTable"></div></section>
    <section class="t-sec" id="guide" aria-labelledby="h-guide"><div class="t-head"><div><h2 id="h-guide">دليل العرض في الصف</h2><p>خطوات قصيرة لاستعمال الدرس في حصة واحدة.</p></div></div>
      <ol class="t-steps">
        <li><h3>قبل الحصة</h3><p>افتح الدرس، ثم <b>القائمة ← خطة الحصة</b> لطباعة ورقة واحدة فيها النواتج وسير الحصة والخطأ الشائع. ومن القائمة نفسها اطبع <b>ورقة العمل</b> ومعها نموذج الإجابة.</p></li>
        <li><h3>بداية الحصة</h3><p>اختر من القائمة مسار <b>«حصة واحدة»</b>، ففيه الشرائح الأساسية فقط. ابدأ بشريحة <b>«أسترجع»</b>: سؤالان من درسين سابقين، ثم اعرض نواتج التعلم.</p></li>
        <li><h3>أثناء الشرح</h3><p>يكبر نص كل شريحة تلقائيًّا إلى أقصى ما تتسع له (<b>«عرض بعيد»</b>)، ويصغر بزر <b>«أ−»</b> إن أردت. واستعمل <b>«عدسة»</b> لتكبير فقرة أو صورة. اطلب من الطلاب أن يكتبوا إجابتهم قبل أن تكشف الإجابة.</p></li>
        <li><h3>التحقق من الفهم</h3><p>اعرض <b>«من المصيب؟»</b>، واطلب من كل طالب أن يختار رأيًا ويذكر دليله. ثم انتقل إلى أسئلة التطبيق والاستدلال.</p></li>
        <li><h3>نهاية الحصة</h3><p>شريحة <b>«نتيجتي»</b> تبيّن مستوى التمكّن وخطوة المعالجة. والمتمكّن ينتقل إلى شريحة <b>«تحدٍّ»</b>.</p></li>
        <li><h3>بعد الحصة</h3><p>أرسل الرابط القصير من <b>القائمة ← مشاركة</b>، أو أضفه إلى مصادر الدرس في منصة مدرستي. وبعد كل وحدة استعمل <b>اختبار الوحدة</b> من صفحة الصف.</p></li>
      </ol>
      <h3 class="t-sub">اختصارات لوحة المفاتيح</h3>
      <div class="keys"><span><kbd>←</kbd> <kbd>مسافة</kbd> التالي</span><span><kbd>→</kbd> السابق</span><span><kbd>↓</kbd> <kbd>↑</kbd> التمرير داخل الشريحة</span><span><kbd>A</kbd> إظهار الإجابات</span><span><kbd>F</kbd> ملء الشاشة</span><span><kbd>B</kbd> عرض بعيد</span><span><kbd>Z</kbd> العدسة</span><span><kbd>T</kbd> المؤقّت</span><span><kbd>M</kbd> القائمة</span></div></section>
    <section class="t-sec" id="offline" aria-labelledby="h-off"><div class="t-head"><div><h2 id="h-off">العمل بلا إنترنت</h2><p>احفظ الدروس قبل الحصة، ثم اعرضها ولو انقطع الاتصال.</p></div><button type="button" class="btn" id="installBtn" hidden>تثبيت المنصة على هذا الجهاز</button></div>
      <ol class="t-steps two">
        <li><h3>حفظ صف كامل</h3><p>افتح صفحة الصف، ثم اضغط <b>«حفظ دروس الصف»</b> وانتظر حتى يكتمل العدّ. يُحفظ الدرس في هذا المتصفح وهذا الجهاز فقط.</p></li>
        <li><h3>حفظ درس واحد</h3><p>من داخل الدرس: <b>القائمة ← حفظ بلا إنترنت</b>.</p></li>
        <li><h3>التثبيت على الحاسب</h3><p>في متصفح كروم أو إيدج: افتح قائمة المتصفح، ثم اختر <b>تثبيت</b>. تظهر المنصة أيقونةً على سطح المكتب.</p></li>
        <li><h3>التثبيت على الجوال</h3><p>في آيفون: زر المشاركة، ثم <b>إضافة إلى الشاشة الرئيسية</b>. وفي أندرويد: قائمة المتصفح، ثم <b>تثبيت التطبيق</b>.</p></li>
      </ol></section>
    <section class="t-sec" aria-labelledby="h-priv"><div class="t-head"><div><h2 id="h-priv">الخصوصية</h2></div></div><p class="t-note plain">لا تطلب المنصة اسمًا ولا حسابًا، ولا تجمع بيانات عن الطلاب. تُحفظ نتيجة الطالب في متصفح جهازه فقط، ويستطيع أن يرسلها إلى معلمه بنفسه. ومن يمسح بيانات المتصفح يمسحها.</p></section>
  </div></div>
'''
def not_found(BASE,SITE,VER): return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>لم نجد هذه الصفحة | {SITE}</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="/science-portal/assets/portal.css?v={VER}"><link rel="stylesheet" href="/science-portal/assets/learn/site.css?v={VER}"><link rel="icon" href="/science-portal/assets/icons/icon.svg" type="image/svg+xml"></head>
<body class="nf"><main><p class="nf-n" aria-hidden="true">٤٠٤</p><h1>لم نجد هذه الصفحة</h1><p>ربما تغيّر الرابط أو كُتب رقم الدرس خطأً. أرقام الدروس من أربع خانات: الصف، ثم الفصل، ثم رقم الدرس. مثال: ٤١٠٣ للصف الرابع، الفصل الأول، الدرس الثالث.</p>
<form id="g"><label for="n">رقم الدرس</label><div><input id="n" inputmode="numeric" maxlength="4" placeholder="٤١٠٣" autocomplete="off"><button class="btn">افتح الدرس</button></div></form><p><a href="/science-portal/">الصفحة الرئيسية</a></p></main>
<script>document.getElementById('g').addEventListener('submit',function(e){{e.preventDefault();var v=document.getElementById('n').value.replace(/[٠-٩]/g,function(d){{return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}}).replace(/\\D/g,'');if(/^[1-6][12]\\d\\d$/.test(v))location.href='/science-portal/'+v+'/';}});</script></body></html>
'''

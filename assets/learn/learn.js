/* ==========================================================
   بوابة العلوم — حصص الدرس الأربع، نواتج التعلم، وضع القراءة، أدوات المعلم
   ملف مشترك لجميع دروس الفصلين. لا يجمع أي بيانات عن الطلاب:
   كل ما يُحفظ يبقى في متصفح الجهاز نفسه.
   إعداد: نايف المطيري
   ========================================================== */
(function(){"use strict";
var D=document,W=window,R=D.documentElement;
if(W.__lx) return; W.__lx=true;
var LX=W.LX=W.LX||{};
var stage=D.getElementById('stage'),vp=D.getElementById('viewport'),bar=D.getElementById('bar'),nav=W.LXnav,PV=W.PV;
if(!stage||!vp||!bar||!nav||!PV) return;
var cfg={}; try{ cfg=JSON.parse(D.getElementById('lx-data').textContent); }catch(e){}
var slides=nav.slides,total=nav.total,ID=cfg.id||location.pathname;

/* ============ أدوات صغيرة ============ */
function $(t,c,h){ var e=D.createElement(t); if(c) e.className=c; if(h!=null) e.innerHTML=h; return e; }
function all(s,r){ return [].slice.call((r||D).querySelectorAll(s)); }
function ls(k,v){ try{ if(v===undefined) return localStorage.getItem(k); if(v===null) localStorage.removeItem(k); else localStorage.setItem(k,v); }catch(e){} return null; }
function ar(n){ return String(n).replace(/\d/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; }); }
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function active(){ return D.querySelector('.slide.on'); }
function reading(){ return R.classList.contains('lx-read'); }
function idx(){ return nav.index(); }
function go(n){ if(PV.partAt) PV.partAt(slides[n],1); nav.show(n); }
function say(t,ms){ PV.say(t,ms); }
var LV={k:'معرفة',a:'تطبيق',r:'استدلال'};
var cover=slides[0]; cfg.title=cfg.title||(cover.querySelector('h1')||{}).textContent||D.title;

/* بنود القوائم التي تجمع نصًّا وكلمات بارزة كانت تنقسم إلى أعمدة؛ نجمعها في سطر واحد متصل */
all('.slide ul.list>li').forEach(function(li){ if(li.childNodes.length<2||li.querySelector('.lxLi,button,input,svg')) return; var w=$('span','lxLi'); while(li.firstChild) w.appendChild(li.firstChild); li.appendChild(w); });

/* ============ حصص الدرس ============ */
var SES=[],HN=['','الأولى','الثانية','الثالثة','الرابعة'];   /* رقم الحصة، وأول شريحة وآخر شريحة */
slides.forEach(function(s,i){ var n=+(s.getAttribute('data-h')||0),c=SES[SES.length-1]; if(!n) return; if(!c||c.n!==n) SES.push({n:n,a:i,b:i}); else c.b=i; });
(cfg.ses||[]).forEach(function(x){ SES.forEach(function(s){ if(s.n===x[0]){ s.t=x[1]; s.p=x[2]; } }); });
function sesAt(i){ for(var k=0;k<SES.length;k++) if(i>=SES[k].a&&i<=SES[k].b) return SES[k]; return null; }
function sesOf(n){ return SES.filter(function(s){ return s.n===n; })[0]; }
function sesName(n){ return n<5?'الحصة '+ar(n):'مراجعة الفصل'; }
function goSes(n){ var s=sesOf(n); if(!s) return; var o=s.a; for(var i=s.a;i<=s.b;i++) if(slides[i].hasAttribute('data-open')){ o=i; break; } jump(o); }
LX.ses=SES; LX.goSes=goSes;
(function(){ var pg=D.getElementById('prog'); if(!pg||total<2) return; SES.slice(1).forEach(function(s){ var u=$('u'); u.style.left=(s.a/total*100).toFixed(2)+'%'; pg.appendChild(u); }); })();

/* ============ مسار «مراجعة سريعة»: الشرائح الأساسية وحدها ============ */
var core=[]; slides.forEach(function(s,i){ if(s.hasAttribute('data-core')) core.push(i); });
var path='full';
function target(i,d){
  if(path==='core'&&core.length){
    var k; if(d>0){ for(k=0;k<core.length;k++) if(core[k]>i) return core[k]; return i; }
    for(k=core.length-1;k>=0;k--) if(core[k]<i) return core[k]; return i;
  }
  return i+d;
}
LX.step=function(i,d){ if(PV.part&&PV.part(slides[i],d)) return i;   /* سؤال آخر في الشريحة نفسها */
  var t=target(i,d); if(t!==i&&PV.partAt) PV.partAt(slides[t],d); return t; };
function nextLabel(){ var q=PV.partOf&&PV.partOf(active()),b=D.getElementById('bNext'); b.innerHTML=reading()?'التالي':q&&q[0]<q[1]-1?'السؤال التالي &#9664;':'التالي &#9664;';
  if(q&&(q[0]<q[1]-1)) b.disabled=false; if(q&&q[0]>0) D.getElementById('bPrev').disabled=false; }
D.addEventListener('pv:tuned',nextLabel);
function setPath(p,quiet){
  path=(p==='core'&&core.length)?'core':'full'; bar.classList.toggle('lx-core',path==='core');
  if(path==='core'&&core.indexOf(idx())<0){ var n=0; core.forEach(function(c){ if(c<=idx()) n=c; }); go(n); } else LX.onShow(idx());
  if(!quiet) say(path==='core'?'مراجعة سريعة: '+ar(core.length)+' شريحة أساسية':'عدنا إلى الدرس كاملًا بحصصه');
}

/* ============ عند عرض كل شريحة ============ */
var counter=D.getElementById('counter'),posT=null;
LX.onShow=function(i){
  var s=slides[i], c;
  if(path==='core'){ c=core.indexOf(i); counter.textContent=reading()?ar(c+1)+' / '+ar(core.length):'مراجعة سريعة: '+ar(c+1)+' من '+ar(core.length);
    D.querySelector('#prog i').style.width=((c+1)/core.length*100)+'%';
    D.getElementById('bNext').disabled=(c===core.length-1); D.getElementById('bPrev').disabled=(c<=0);
  } else { var q=sesAt(i); counter.textContent=reading()?ar(i+1)+' / '+ar(total):q?sesName(q.n)+' | شريحة '+ar(i-q.a+1)+' من '+ar(q.b-q.a+1):'الشريحة '+ar(i+1)+' من '+ar(total); }
  var b=PV.bodyOf(s); if(b) b.scrollTop=0;
  if(reading()){ tuneRead(s); W.scrollTo(0,0); }
  if(s.getAttribute('data-lx')==='res') renderRes(s);
  if(s.getAttribute('data-bk')==='rres') renderRev(s);
  nextLabel();
  stopSpeak(true); setTimeout(moreChip,60); setTimeout(moreChip,420);
  clearTimeout(posT); posT=setTimeout(function(){ if(i>1&&i<total-1){ ls('lxPos:'+ID,JSON.stringify([i,Date.now(),total])); ls('lxLast',String(ID)); } else if(i>=total-1) ls('lxPos:'+ID,null); },900);
};

/* ============ التمرير داخل الشريحة: لا يختفي نص ============ */
var chip=$('button'); chip.id='lxMore'; chip.type='button'; chip.innerHTML='المزيد أسفل الشريحة <span aria-hidden="true">▼</span>'; stage.appendChild(chip);
function sbody(){ var s=active(); if(!s) return null; return PV.bodyOf(s)||all('.se-facts,.se-controls,.se-result',s).filter(function(e){ return e.scrollHeight>e.clientHeight+6; })[0]||null; }
function canScroll(b){ return b&&!reading()&&b.scrollHeight>b.clientHeight+6; }
function moreChip(){ var b=sbody(); chip.classList.toggle('on',!!(canScroll(b)&&b.scrollTop+b.clientHeight<b.scrollHeight-10)); }
function smooth(b,y){ if(b.scrollTo) try{ b.scrollTo({top:y,behavior:'smooth'}); return; }catch(e){} b.scrollTop=y; }
chip.addEventListener('click',function(e){ e.stopPropagation(); var b=sbody(); if(b) smooth(b,b.scrollTop+b.clientHeight*0.82); });
stage.addEventListener('scroll',moreChip,true);
D.addEventListener('pv:tuned',moreChip);
W.addEventListener('resize',function(){ setTimeout(moreChip,300); });
var wLock=0;
vp.addEventListener('wheel',function(e){
  if(reading()){ e.stopPropagation(); return; }
  if(PV.mode()!=='off') return;
  var t=e.target, p=t; while(p&&p!==stage){ if(p.scrollHeight>p.clientHeight+6&&/(auto|scroll)/.test(getComputedStyle(p).overflowY)){ var dn=e.deltaY>0, end=dn?p.scrollTop+p.clientHeight>=p.scrollHeight-3:p.scrollTop<=3;
      if(!end){ e.stopPropagation(); wLock=Date.now()+450; return; } } p=p.parentElement; }
  if(Date.now()<wLock) e.stopPropagation();
},{capture:true,passive:true});

/* عند إظهار إجابة: انتقل إليها إن كانت خارج الشاشة */
function settle(){ var s=active(),b=sbody(); if(reading()||!s||!b) return; var open=s.querySelector('.ans.show,.quiz.done,.lxTalk.done,.lxTry');
  if(!open){ if(s.classList.contains('pv-snug')) PV.tune(s); } else if(canScroll(b)&&!s.classList.contains('pv-snug')){ var f=parseFloat(s.getAttribute('data-pvf')||'1'); PV.snug(s,true); if(f!==1) PV.setF(s,f); } moreChip(); }
D.getElementById('bAns').addEventListener('click',function(){ setTimeout(settle,30); });
D.addEventListener('click',function(e){ if(e.detail>0&&e.target.closest&&e.target.closest('#stage button')) setTimeout(function(){ var a=D.activeElement; if(a&&a.tagName==='BUTTON') a.blur(); },0); });
function reveal(el){ setTimeout(function(){ var b=sbody(); if(!el||!b) return;
  if(reading()){ var z=el.getBoundingClientRect(),lim=W.innerHeight-84; if(z.bottom>lim) W.scrollBy({top:Math.min(z.bottom-lim+10,z.top-12),behavior:'smooth'}); return; }
  settle();
  if(canScroll(b)&&b.contains(el)){ var r=b.getBoundingClientRect(),q=el.getBoundingClientRect(),k=(r.height/b.clientHeight)||1;
    if(q.bottom>r.bottom-6) smooth(b,b.scrollTop+(Math.min(q.bottom-r.bottom+18*k,q.top-r.top-8))/k); }
  moreChip(); },40); }

/* ============ لوحة المفاتيح واللمس ============ */
var CLICKY='.fCard,.eHot,.eStepPill,.fChip,.se-node,[data-lxk]';
W.addEventListener('keydown',function(e){
  var t=e.target,k=e.key;
  if(t&&(/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)||t.isContentEditable)){ if(k!=='Escape') e.stopPropagation(); return; }
  if(veil&&veil.classList.contains('on')){ if(k==='Escape'){ e.preventDefault(); closeAll(); } e.stopPropagation(); return; }
  if((k===' '||k==='Enter')&&t&&t!==D.body&&t.closest){
    var c=t.closest(CLICKY); if(c&&!/^(BUTTON|A|SUMMARY)$/.test(c.tagName)){ e.preventDefault(); e.stopImmediatePropagation(); c.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true})); return; }
    if(t.closest('button,a,summary,label')){ e.stopImmediatePropagation(); return; }
  }
  if(PV.mode()!=='off'||e.ctrlKey||e.altKey||e.metaKey) return;
  if(reading()){ if(/^(PageDown|PageUp|Home|End| )$/.test(k)) e.stopImmediatePropagation(); return; }
  var b=sbody();
  if(canScroll(b)){
    var dn=b.scrollTop+b.clientHeight<b.scrollHeight-10, up=b.scrollTop>4;
    if((k==='ArrowDown'||k===' '||k==='PageDown')&&dn){ e.preventDefault(); e.stopImmediatePropagation(); smooth(b,b.scrollTop+b.clientHeight*(k==='ArrowDown'?0.4:0.82)); return; }
    if((k==='ArrowUp'||k==='PageUp')&&up){ e.preventDefault(); e.stopImmediatePropagation(); smooth(b,b.scrollTop-b.clientHeight*(k==='ArrowUp'?0.4:0.82)); return; }
  }
  if(e.code==='KeyM'){ e.preventDefault(); openMenu(); }
  var dg=/^[1-5١-٥]$/.test(k)?'١٢٣٤٥'.indexOf(k)+1||+k:0; if(dg&&sesOf(dg)){ e.preventDefault(); goSes(dg); return; }
  var kb={KeyA:'bAns',KeyF:'bFull',KeyT:'bTimer'}[e.code]; if(kb&&(kb=D.getElementById(kb))){ e.preventDefault(); kb.click(); }
},true);
/* السحب على شريط المحاكاة أو جدول يُمرَّر لا يقلّب الشريحة */
var tx=0,ty=0;
vp.addEventListener('touchstart',function(e){ var t=e.changedTouches[0]; tx=t.clientX; ty=t.clientY; if(e.target.closest&&e.target.closest('input,textarea,select,.lxTblWrap,#tPanel')) e.stopPropagation(); },{capture:true,passive:true});
vp.addEventListener('touchend',function(e){
  if(e.target.closest&&e.target.closest('input,textarea,select,.lxTblWrap,#tPanel')){ e.stopPropagation(); return; }
  if(reading()){ var t=e.changedTouches[0],dx=Math.abs(t.clientX-tx),dy=Math.abs(t.clientY-ty); if(dx<80||dx<dy*2.2) e.stopPropagation(); }
},{capture:true,passive:true});

/* ============ الأسئلة: خلط الخيارات، وتفسير، وتسجيل المحاولة الأولى ============ */
var LAST=/(مما سبق|جميع ما|كل ما سبق|^لا شيء|^متساوي|لا يمكن المعرفة|^لا أحد|لا هذا ولا ذاك|^كلها|^لا يوجد)/;
var strip=function(t){ return (t||'').replace(/[\u064B-\u0652\u0670\u0640]/g,'').trim(); };
var quizzes=all('.quiz:not(.lxPrev):not([data-set])'); /* أسئلة الاسترجاع من دروس سابقة وأسئلة الإثراء لا تدخل في نتيجة هذا الدرس */
var revQ=all('.quiz[data-set="r"]'),revS={}; /* نموذج اختبار الفصل: نتيجته مستقلة */
function shuffleQuiz(q){
  var box=q.querySelector('.opts'); if(!box) return; var o=all('.opt',box),a=[],z=[];
  o.forEach(function(x){ (LAST.test(strip(x.textContent))?z:a).push(x); });
  for(var i=a.length-1;i>0;i--){ var j=Math.floor(Math.random()*(i+1)),t=a[i]; a[i]=a[j]; a[j]=t; }
  a.concat(z).forEach(function(x){ box.appendChild(x); });
}
all('.quiz').forEach(function(q){
  var r=parseInt(q.getAttribute('data-right'),10),o=all('.opt',q); if(o[r]) o[r].setAttribute('data-ok','1');
  if(!q.hasAttribute('data-lv')) q.setAttribute('data-lv','k');
  var f=q.querySelector('.fb'); if(f){ f.setAttribute('role','status'); f.setAttribute('aria-live','polite'); }
  shuffleQuiz(q);
});
var score={}; /* رقم السؤال: صحيح/خطأ من المحاولة الأولى */
stage.addEventListener('click',function(e){
  var t=e.target.closest?e.target:null; if(!t) return;
  var o=t.closest('.quiz .opt');
  if(o){ var q=o.closest('.quiz'),n=quizzes.indexOf(q);
    if(n>=0&&!(n in score)){ score[n]=o.hasAttribute('data-ok')?1:0; saveRes(); }
    var rv=revQ.indexOf(q); if(rv>=0&&!(rv in revS)) revS[rv]=o.hasAttribute('data-ok')?1:0;
    if(!reading()){ var fb=q.querySelector('.fb'); if(fb) fb.textContent=o.hasAttribute('data-ok')?'✔ أحسنت!':'✖ الصحيحة بالأخضر'; }
    q.classList.add('done'); reveal(q.querySelector('.why')||q.querySelector('.fb')); return; }
  var a=t.closest('.ansBtn'); if(a){ var x=a.parentNode.querySelector('.ans'); setTimeout(function(){ if(x&&x.classList.contains('show')) reveal(x); else settle(); },20); return; }
  var s=t.closest('.lxSay'); if(s){ var w=s.parentNode; all('.lxSay',w).forEach(function(b){ var ok=b.getAttribute('data-ok')==='1'; b.classList.toggle('ok',ok); b.classList.toggle('no',b===s&&!ok); b.setAttribute('aria-pressed',b===s?'true':'false'); });
    w.classList.add('done'); reveal(w.nextElementSibling); }
});
function tally(){ var r={k:[0,0],a:[0,0],r:[0,0],n:0,ok:0}; for(var n in score){ var l=quizzes[n].getAttribute('data-lv')||'k'; r[l][1]++; r.n++; if(score[n]){ r[l][0]++; r.ok++; } } return r; }
function saveRes(){ var r=tally(); if(r.n<Math.min(4,quizzes.length)) return; ls('lxRes:'+ID,JSON.stringify({p:Math.round(r.ok/r.n*100),n:r.n,of:quizzes.length,d:Date.now()})); }
/* أسئلة بطاقات خروج الحصص السابقة تُحسب إن أُجيب عنها، ولا يُطالب بها في الحصة الرابعة */
function due(){ return quizzes.filter(function(q,n){ return n in score||(sesAt(slides.indexOf(q.closest('.slide')))||{n:4}).n>=4; }).length; }
function cat(p){ return p>=80?['متمكّن','#1F8A5F']:p>=50?['قريب من التمكّن','#B7791F']:['يحتاج إلى دعم','#C0392B']; }
function wipe(Q){ Q.forEach(function(q){ q.classList.remove('done'); all('.opt',q).forEach(function(o){ o.classList.remove('right','wrong'); }); var f=q.querySelector('.fb'); if(f) f.textContent=''; shuffleQuiz(q); }); }
function resetQuiz(){ score={}; wipe(quizzes);
  all('.lxTalk').forEach(function(w){ w.classList.remove('done'); all('.lxSay',w).forEach(function(b){ b.classList.remove('ok','no'); }); }); }
LX.resetQuiz=resetQuiz;

/* ============ شريحة «نتيجتي» ============ */
function firstQuizSlide(){ var h=sesOf(4); for(var i=h?h.a:0;i<slides.length;i++) if(slides[i].querySelector('.quiz:not(.lxPrev):not([data-set])')) return i; return 0; }
function firstExplain(){ for(var i=0;i<slides.length;i++){ var t=slides[i].querySelector('.head .tag'); if(t&&/^(ال)?شرح/.test(strip(t.textContent))) return i; } return 1; }
function renderRes(s){
  var box=s.querySelector('.lxResBox'); if(!box) return; var r=tally(),tot=due(),bye=!reading()&&byeAt()>idx()?'<button type="button" class="lxBtn alt" data-act="bye" title="تخطّي شرائح التوسّع إذا ضاق الوقت">إلى بطاقة الخروج</button>':'';
  if(!r.n){ box.innerHTML='<div class="lxNext"><b>لم تبدأ بعد.</b> أجب عن أسئلة التقويم وأسئلة التطبيق والاستدلال، ثم عُد إلى هذه الشريحة لترى مستواك في كل مهارة وما خطوتك التالية.</div><div class="lxBtns"><button type="button" class="lxBtn" data-act="start">ابدأ الأسئلة</button>'+bye+'</div>'; }
  else{
    var p=Math.round(r.ok/r.n*100),c=cat(p),h='<div class="lxRes">'+ring(p,c)+'<div class="lxBars">';
    ['k','a','r'].forEach(function(l){ if(!r[l][1]) return; h+='<div class="lxBar '+l+'"><span class="lxLv '+l+'">'+LV[l]+'</span><i><b style="width:'+Math.round(r[l][0]/r[l][1]*100)+'%"></b></i><span class="n">'+ar(r[l][0])+' من '+ar(r[l][1])+'</span></div>'; });
    if(r.n<tot) h+='<div class="lxPriv">أجبتَ عن '+ar(r.n)+' من '+ar(tot)+(tot%100>=3&&tot%100<=10?' أسئلة':' سؤالًا')+'. أكمل الباقي لتكون النتيجة أدقّ.</div>';
    h+='</div></div>';
    var fix=s.getAttribute('data-fix'),up=p>=80;
    h+='<div class="lxNext">'+(up?'<b>أحسنت!</b> انتقل إلى شريحة «تحدٍّ» أو إلى الدرس التالي.':'<b>خطوتك التالية:</b> '+(fix?fix+' ':'')+'ثم أعد المحاولة.')+'</div>';
    h+='<div class="lxBtns">'+(up?'<button type="button" class="lxBtn" data-act="up">شريحة التحدي</button>':'<button type="button" class="lxBtn" data-act="exp">أراجع الشرح</button>')+'<button type="button" class="lxBtn alt" data-act="retry">أعيد المحاولة</button><button type="button" class="lxBtn alt" data-act="send">أرسل نتيجتي للمعلم</button>'+bye+'</div>';
    box.innerHTML=h;
  }
  settleBox(s);
}
function settleBox(s){ if(reading()) tuneRead(s); else { s.removeAttribute('data-pvf'); if(s.classList.contains('on')) PV.tune(s); } setTimeout(moreChip,60); }
/* نتيجة نموذج اختبار الفصل، والدرس الذي أعود إليه */
function ring(p,c){ var C=2*Math.PI*88; return '<div class="lxRing"><svg class="keep" viewBox="0 0 220 220" role="img" aria-label="النسبة '+ar(p)+' في المئة"><circle cx="110" cy="110" r="88" fill="none" stroke="#E6E9EE" stroke-width="22"/><circle cx="110" cy="110" r="88" fill="none" stroke="'+c[1]+'" stroke-width="22" stroke-linecap="'+(p?'round':'butt')+'" stroke-dasharray="'+(C*p/100).toFixed(1)+' '+C.toFixed(1)+'" transform="rotate(-90 110 110)"/><text x="110" y="126" text-anchor="middle" direction="rtl" font-size="50" font-weight="700" fill="'+c[1]+'">'+ar(p)+'٪</text></svg><span class="cat" style="color:'+c[1]+'">'+c[0]+'</span></div>'; }
function firstRev(){ for(var i=0;i<slides.length;i++) if(slides[i].querySelector('.quiz[data-set="r"]')) return i; return 0; }
function renderRev(s){
  var box=s.querySelector('.lxResBox'),N=[],L={},n=0,ok=0,h; if(!box) return; try{ N=JSON.parse(s.getAttribute('data-les'))||[]; }catch(e){}
  for(var k in revS){ n++; ok+=revS[k]; var l=+(revQ[k].getAttribute('data-les')||0); if(l){ L[l]=L[l]||[0,0]; L[l][1]++; L[l][0]+=revS[k]; } }
  if(!n) h='<div class="lxNext"><b>لم تبدأ بعد.</b> أجب عن أسئلة الاختبار، ثم عُد إلى هذه الشريحة لتعرف مستواك والدرس الذي تعود إليه.</div><div class="lxBtns"><button type="button" class="lxBtn" data-act="rstart">ابدأ الاختبار</button></div>';
  else { var p=Math.round(ok/n*100),c=cat(p),weak=[]; h='<div class="lxRes">'+ring(p,c)+'<div class="lxBars lxLes">';
    N.forEach(function(x,i){ var v=L[i+1]; if(!v) return; if(v[0]/v[1]<0.8) weak.push(x); h+='<div class="lxBar"><span class="nm">'+esc(x[0])+'</span><i><b style="width:'+Math.round(v[0]/v[1]*100)+'%"></b></i><span class="n">'+ar(v[0])+' من '+ar(v[1])+'</span></div>'; });
    if(n<revQ.length) h+='<div class="lxPriv">أجبتَ عن '+ar(n)+' من '+ar(revQ.length)+'. أكمل الباقي لتكون النتيجة أدقّ.</div>';
    h+='</div></div><div class="lxNext">'+(p>=80&&!weak.length?'<b>أحسنت!</b> أنت جاهز للفصل التالي.':weak.length?'<b>خطوتك التالية:</b> أعود إلى '+(weak.length>1?'هذه الدروس، ثم أعيد الاختبار.':'هذا الدرس، ثم أعيد الاختبار.'):'<b>خطوتك التالية:</b> أراجع الأسئلة التي أخطأت فيها، ثم أعيد الاختبار.')+'</div><div class="lxBtns">'+weak.map(function(x){ return '<a class="lxBtn" href="'+esc(x[1])+'">'+esc(x[0])+'</a>'; }).join('')+'<button type="button" class="lxBtn alt" data-act="rretry">أعيد الاختبار</button></div>'; }
  box.innerHTML=h; settleBox(s);
}
stage.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('[data-act]'); if(!b) return; var a=b.getAttribute('data-act');
  if(a==='start'||a==='retry'){ if(a==='retry') resetQuiz(); jump(firstQuizSlide()); }
  else if(a==='rstart'||a==='rretry'){ if(a==='rretry'){ revS={}; wipe(revQ); } jump(firstRev()); }
  else if(a==='exp') jump(firstExplain());
  else if(a==='bye') jump(byeAt());
  else if(a==='up'){ for(var i=0;i<slides.length;i++) if(slides[i].getAttribute('data-lx')==='up'){ jump(i); break; } }
  else if(a==='send'){ var r=tally(),p=Math.round(r.ok/r.n*100); share('أنهيت درس «'+cfg.title+'» — علوم الصف '+(cfg.gn||'')+'.\nنتيجتي: '+ar(r.ok)+' من '+ar(r.n)+' ('+cat(p)[0]+').\nاسمي: ........\n'+(cfg.short||location.href.split('#')[0])); }
});
function jump(i){ if(path==='core'&&core.indexOf(i)<0) setPath('full',true); go(i); }
LX.jump=jump;

/* ============ افتتاحية الحصة، والتجربة الرقمية، وإكمال المفردات ============ */
stage.addEventListener('click',function(e){ var t=e.target.closest?e.target:null,b; if(!t) return;
  if((b=t.closest('[data-goh]'))){ goSes(+b.getAttribute('data-goh')); return; }
  if((b=t.closest('.lxMin'))){ stageGo(b); return; }
  if((b=t.closest('.lxTryB'))){ var r=b.closest('tr'),c=r.querySelector('td.lc:not(.on):not(.avg)'); if(!c) return; c.textContent=c.getAttribute('data-v'); c.classList.add('on'); r.querySelector('.bar u').style.width=c.getAttribute('data-w')+'%';
    if(!r.querySelector('td.lc:not(.on):not(.avg)')){ b.disabled=true; b.textContent='✓'; var v=r.querySelector('td.avg'); if(v){ v.textContent=v.getAttribute('data-v'); v.classList.add('on'); } } return; }
  if((b=t.closest('.bkGap'))){ if(b.classList.contains('ok')) return; all('.bkGap',b.closest('.bkFill')).forEach(function(x){ x.classList.toggle('sel',x===b); }); return; }
  if((b=t.closest('.bkWord'))){ if(b.classList.contains('used')) return; var f=b.closest('.bkFill'),g=f.querySelector('.bkGap.sel:not(.ok)')||f.querySelector('.bkGap:not(.ok)'); if(!g) return;
    if(g.getAttribute('data-a')===b.getAttribute('data-w')){ g.classList.remove('sel','no'); g.classList.add('ok'); b.classList.add('used'); var nx=f.querySelector('.bkGap:not(.ok)'); if(nx) nx.classList.add('sel'); else say('أحسنت! اكتملت الجمل'); }
    else { g.classList.remove('no'); void g.offsetWidth; g.classList.add('no','sel'); setTimeout(function(){ g.classList.remove('no'); },700); } }
});
all('.bkFill').forEach(function(f){ var g=f.querySelector('.bkGap'); if(g) g.classList.add('sel'); });
D.getElementById('bAns').addEventListener('click',function(){ var on=/إخفاء/.test(this.textContent); all('.bkFill').forEach(function(f){ all('.bkGap',f).forEach(function(g){ g.classList.toggle('ok',on); g.classList.remove('sel'); }); all('.bkWord',f).forEach(function(w){ w.classList.toggle('used',on); }); if(!on){ var g=f.querySelector('.bkGap'); if(g) g.classList.add('sel'); } }); });
/* مؤقّت المرحلة: شارة صغيرة في الشريط لا تغطي الشريحة */
var clock=$('button'),ckT=null,ckL=0; clock.type='button'; clock.id='lxClock'; clock.title='مؤقّت المرحلة: اضغط لإيقافه'; clock.setAttribute('aria-label','مؤقّت المرحلة، اضغط لإيقافه'); bar.insertBefore(clock,D.getElementById('counter'));
function ckOff(){ clearInterval(ckT); ckT=null; clock.className=''; }
clock.addEventListener('click',function(e){ e.stopPropagation(); ckOff(); });
function ckOn(m){ ckOff(); ckL=m*60; clock.className='on'; clock.textContent='⏱ '+fmt(ckL); ckT=setInterval(function(){ ckL--; clock.textContent=ckL>0?'⏱ '+fmt(ckL):'انتهى الوقت'; if(ckL<=0){ clearInterval(ckT); ckT=null; clock.className='on end'; beep(); } },1000); }
/* مراحل كل حصة: أول شريحة في كل مرحلة (data-st يكتبه البناء من شرائح الحصة نفسها) */
function stages(n){ var s=sesOf(n),A=[]; if(!s) return A; for(var i=s.a;i<=s.b;i++){ var k=+slides[i].getAttribute('data-st'); if(k&&A[k-1]===undefined) A[k-1]=i; } for(i=0;i<A.length;i++) if(A[i]===undefined) A[i]=-1; return A; }
function stageGo(b){ var o=b.closest('.slide'),n=+o.getAttribute('data-open'),k=all('.lxMin',o).indexOf(b),i=stages(n)[k]; ckOn(+b.getAttribute('data-min')); if(i>0) jump(i); }
LX.stages=stages;
function byeAt(){ var A=stages(4); return A.length?A[A.length-1]:-1; }
counter.setAttribute('role','button'); counter.setAttribute('tabindex','0'); counter.setAttribute('title','حصص الدرس'); counter.addEventListener('click',function(){ openMenu(); }); counter.addEventListener('keydown',function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); e.stopPropagation(); openMenu(); } });

/* ============ المحاولة قبل الكشف ============ */
function tryOn(){ var v=ls('lxTry'); return v===null?reading():v==='1'; }
W.addEventListener('click',function(e){
  var b=e.target.closest?e.target.closest('.ansBtn'):null; if(!b||b.__pass||!tryOn()||b.getAttribute('data-tried')) return;
  var box=b.parentNode.querySelector('.ans'); if(!box||box.classList.contains('show')) return;
  e.preventDefault(); e.stopImmediatePropagation(); b.setAttribute('data-tried','1');
  var t=$('div','lxTry','<span class="hint">أكتب إجابتي أو أقولها بصوت مسموع، ثم أقارنها بالإجابة. (ما أكتبه لا يُحفظ ولا يُرسل)</span><textarea aria-label="إجابتي" placeholder="إجابتي…"></textarea><div class="row2"><button type="button" class="ansBtn" data-tried="1">أقارن بالإجابة</button></div>');
  b.style.display='none'; b.parentNode.insertBefore(t,box);
  t.querySelector('button').addEventListener('click',function(ev){ ev.stopPropagation(); ev.preventDefault(); this.parentNode.style.display='none'; t.querySelector('.hint').style.display='none';
    b.style.display=''; b.__pass=true; b.click(); b.__pass=false;
    if(!b.parentNode.querySelector('.lxSelf')){ var s=$('div','lxSelf','<span>إجابتي:</span><button type="button">صحيحة</button><button type="button">ناقصة</button><button type="button">أحتاج مراجعة</button>'); b.parentNode.appendChild(s);
      s.addEventListener('click',function(x){ if(x.target.tagName!=='BUTTON') return; all('button',s).forEach(function(q){ q.classList.toggle('on',q===x.target); }); }); }
    if(reading()) tuneRead(active()); reveal(box); });
  if(reading()) tuneRead(active()); reveal(t); setTimeout(function(){ try{ t.querySelector('textarea').focus({preventScroll:true}); }catch(x){} },60);
},true);

/* ============ وضع القراءة ============ */
var PT=[[12,13],[16,14.2],[20,15.6],[24,17],[30,18.2],[34,19.2],[38,20.2],[46,23],[60,26],[72,28],[94,34],[140,40]];
function mapSize(b){ for(var i=1;i<PT.length;i++) if(b<=PT[i][0]){ var p=PT[i-1],q=PT[i]; return p[1]+(Math.max(b,p[0])-p[0])/(q[0]-p[0])*(q[1]-p[1]); } return 40; }
var rz=parseFloat(ls('lxZoom')||'1')||1;
function tuneRead(s){ if(!s) return; var k=rz*((cfg.g&&cfg.g<=2)?1.12:1);
  PV.bases(s); s.__pvs=true;
  all('*',s).forEach(function(el){ if(el.closest('svg')) return; var b=PV.baseSize(el); if(b){ el.style.fontSize=(mapSize(b)*k).toFixed(1)+'px'; el.style.lineHeight=''; } }); }
function untune(){ slides.forEach(function(s){ PV.clearF(s); }); }
function wantRead(){ var v=ls('lxView'); if(v==='slide') return false; if(v==='read') return true; return Math.min(W.innerWidth,W.innerHeight)<540; }
function setRead(on,user){
  if(user) ls('lxView',on?'read':'slide');
  if(on===reading()){ return; }
  PV.closeLens(); untune(); closeTools();
  if(on){ /* أحجام الأصل تُقاس قبل تبديل التنسيق */ all('.slide *').forEach(function(el){ if(!el.closest('svg')) PV.baseSize(el); }); }
  R.classList.toggle('lx-read',on);
  if(on) wrapTables();
  PV.later(); if(!on) PV.retune();
  labelBar(); LX.onShow(idx());
}
function wrapTables(){ all('.slide table').forEach(function(t){ if(t.parentElement.classList.contains('lxTblWrap')) return; var w=$('div','lxTblWrap'); t.parentNode.insertBefore(w,t); w.appendChild(t); }); }
var rzT=null;
W.addEventListener('resize',function(){ clearTimeout(rzT); rzT=setTimeout(function(){ if(D.activeElement&&/^(TEXTAREA|INPUT)$/.test(D.activeElement.tagName)) return; setRead(wantRead()); },180); });
function zoomRead(d){ rz=Math.max(0.85,Math.min(1.5,Math.round((rz+d)*100)/100)); ls('lxZoom',String(rz)); slides.forEach(function(s){ PV.clearF(s); }); tuneRead(active()); say('حجم الخط: '+ar(Math.round(rz*100))+'٪',1200); }

/* ============ استمع: قراءة الشريحة بصوت الجهاز ============ */
var syn=W.speechSynthesis,voice=null,spk=null;
function pickVoice(){ if(!syn) return; var v=syn.getVoices().filter(function(x){ return /^ar/i.test(x.lang); }); if(!v.length) return;
  voice=v.filter(function(x){ return /natural|online/i.test(x.name); })[0]||v.filter(function(x){ return /SA/i.test(x.lang); })[0]||v[0]; bSay.style.display=''; }
function clean(t){ return (t||'').replace(/[—–•●○◆▶◀▼✔✖↻⟲⛶🔍]/g,'، ').replace(/[\u{1F000}-\u{1FFFF}\u2600-\u27BF]/gu,' ').replace(/……+|\.{3,}/g,' ').replace(/\s+/g,' ').trim(); }
function stopSpeak(q){ if(spk){ spk.stop=true; spk=null; } if(syn) syn.cancel(); all('.lxSpk').forEach(function(x){ x.classList.remove('lxSpk'); }); bSay.classList.remove('pv-on'); bSay.setAttribute('aria-pressed','false'); }
function speak(){
  if(spk){ stopSpeak(); return; } if(!syn||!voice){ say('لا يتوفر صوت عربي في هذا الجهاز'); return; }
  var s=active(),bl=PV.blocksOf(s).filter(function(b){ return b.getClientRects().length&&clean(b.textContent).length>1&&!b.closest('button.ansBtn,.lxLv'); }),me={stop:false},i=0; spk=me; bSay.classList.add('pv-on'); bSay.setAttribute('aria-pressed','true');
  (function next(){ all('.lxSpk').forEach(function(x){ x.classList.remove('lxSpk'); }); if(me.stop) return; if(i>=bl.length){ stopSpeak(); return; }
    var b=bl[i++],u=new SpeechSynthesisUtterance(clean(b.textContent)); u.voice=voice; u.lang=voice.lang; u.rate=(cfg.g&&cfg.g<=3)?0.82:0.92; b.classList.add('lxSpk');
    if(b.scrollIntoView) try{ b.scrollIntoView({block:'nearest',behavior:'smooth'}); }catch(e){}
    u.onend=next; u.onerror=function(){ if(!me.stop) next(); }; syn.speak(u); })();
}

/* ============ أزرار الشريط ============ */
var brand=D.getElementById('brand');
function mk(id,label,title,fn,cls){ var b=$('button',cls||''); b.type='button'; b.id=id; b.innerHTML=label; b.title=title; b.setAttribute('aria-label',title); b.addEventListener('click',function(e){ e.stopPropagation(); fn(); }); return b; }
var bMenu=mk('lxMenuBtn','☰ <span>القائمة</span>','قائمة الدرس والأدوات (M)',function(){ openMenu(); });
bar.insertBefore(bMenu,bar.firstChild);
var bHome=D.getElementById('bHome'); if(bHome) bHome.style.display='none';
[['bAns','إظهار كل الإجابات أو إخفاؤها (A)'],['bFull','ملء الشاشة (F)']].forEach(function(x){ var b=D.getElementById(x[0]); if(b) b.title=x[1]; });
var bT=mk('bTimer','⏱','مؤقّت النشاط (T)',function(){ tool('t'); },'lxIc'),bP=mk('bPick','🎲','اختيار طالب عشوائيًا',function(){ tool('p'); },'lxIc'),bSay=mk('lxSpeak','🔊','استمع إلى الشريحة بصوت الجهاز',speak,'lxIc');
bSay.style.display='none'; [bT,bP,bSay].forEach(function(b){ bar.insertBefore(b,brand); });
if(syn){ pickVoice(); if(syn.addEventListener) syn.addEventListener('voiceschanged',pickVoice); else syn.onvoiceschanged=pickVoice; setTimeout(pickVoice,1200); }
function labelBar(){ var r=reading(),a=D.getElementById('bAns'); bMenu.innerHTML=r?'☰':'☰ <span>القائمة</span>'; D.getElementById('bPrev').innerHTML=r?'السابق':'&#9654; السابق'; nextLabel();
  bar.classList.remove('pv-tight'); if(!r&&bar.scrollWidth>bar.clientWidth+2) bar.classList.add('pv-tight'); }

/* المؤقّت واختيار الطالب دون تكرار */
var P=D.getElementById('tPanel'); if(!P){ P=$('div'); P.id='tPanel'; stage.appendChild(P); }
var T=null,left=0,TM='',N=Math.max(2,Math.min(60,parseInt(ls('lxN')||'30',10)||30)),bag=[];
function fmt(s){ var m=Math.floor(s/60),r=s%60; return ar(m)+':'+ar(r<10?'0'+r:r); }
function closeTools(){ clearInterval(T); T=null; if(P){ P.className=''; } TM=''; }
function beep(){ try{ var A=W.AudioContext||W.webkitAudioContext,c=new A(); [0,0.28,0.56].forEach(function(t){ var o=c.createOscillator(),g=c.createGain(); o.frequency.value=880; g.gain.setValueAtTime(0.18,c.currentTime+t); g.gain.exponentialRampToValueAtTime(0.001,c.currentTime+t+0.22); o.connect(g); g.connect(c.destination); o.start(c.currentTime+t); o.stop(c.currentTime+t+0.24); }); }catch(e){} }
function tool(k){ if(TM===k){ closeTools(); return; } closeTools(); TM=k; P.className='show';
  if(k==='t'){ left=0; P.innerHTML='<div class="ttl">مؤقّت النشاط</div><div class="big" id="tBig" role="timer">'+fmt(0)+'</div><div class="row">'+[1,2,3,5,10].map(function(m){ return '<button type="button" data-m="'+m+'">'+ar(m)+' د</button>'; }).join('')+'<button type="button" data-p="1">+١ د</button><button type="button" data-x="1">إغلاق</button></div>'; }
  else P.innerHTML='<div class="ttl">اختيار طالب (عدد الطلاب: <b id="pN">'+ar(N)+'</b>)</div><div class="big" id="pBig" aria-live="polite">؟</div><div class="row"><button type="button" data-n="-5">−٥</button><button type="button" data-n="-1">−١</button><button type="button" data-n="1">+١</button><button type="button" data-n="5">+٥</button><button type="button" class="go" data-go="1">اختر رقمًا</button><button type="button" data-x="1">إغلاق</button></div><div class="ttl" id="pL">لا يتكرر الرقم حتى يُختار الجميع</div>'; }
function tick(){ left--; var g=D.getElementById('tBig'); if(g) g.textContent=fmt(Math.max(left,0)); if(left<=0){ clearInterval(T); T=null; P.classList.add('done'); if(g) g.textContent='انتهى الوقت'; beep(); } }
P.addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; e.stopPropagation(); var g;
  if(b.hasAttribute('data-x')){ closeTools(); return; }
  if(b.hasAttribute('data-m')||b.hasAttribute('data-p')){ left=b.hasAttribute('data-p')?left+60:+b.getAttribute('data-m')*60; P.classList.remove('done'); D.getElementById('tBig').textContent=fmt(left); clearInterval(T); T=setInterval(tick,1000); return; }
  if(b.hasAttribute('data-n')){ N=Math.max(2,Math.min(60,N+ +b.getAttribute('data-n'))); ls('lxN',String(N)); bag=[]; D.getElementById('pN').textContent=ar(N); return; }
  if(b.hasAttribute('data-go')){ if(!bag.length) for(var i=1;i<=N;i++) bag.push(i); var w=bag.splice(Math.floor(Math.random()*bag.length),1)[0],k=0; g=D.getElementById('pBig'); clearInterval(T);
    T=setInterval(function(){ if(++k>12){ clearInterval(T); T=null; g.textContent=ar(w); D.getElementById('pL').textContent=bag.length?'بقي '+ar(bag.length)+' لم يُختاروا بعد':'اكتمل اختيار الجميع، وتبدأ دورة جديدة'; } else g.textContent=ar(1+Math.floor(Math.random()*N)); },70); }
});

/* ============ القائمة ============ */
var veil=$('div','lxVeil'); D.body.appendChild(veil); veil.addEventListener('click',function(e){ if(e.target===veil) closeAll(); });
var lastFocus=null;
function closeAll(){ veil.classList.remove('on'); veil.innerHTML=''; if(lastFocus&&lastFocus.focus) try{ lastFocus.focus({preventScroll:true}); }catch(e){} }
var MAP=[[/^(الأهداف|أهداف التعلم|موقع الدرس|نواتج التعلم)$/,'أهداف الدرس'],[/^(افتتاحية|الوحدة|الفصل |مفردات الفكرة)/,'افتتاحية الفصل'],[/^(التهيئة|تمهيد|أنظر وأتساءل|معرفة سابقة|المعرفة السابقة|أسرتي)/,'التهيئة'],[/^(المفردات|مفردات|الفكرة الرئيسة|مهارة القراءة|أقرأ وأتعلم)/,'المفردات والفكرة الرئيسة'],[/^(أستكشف|نشاط استقصائي|السلامة|تعليمات السلامة|أستخلص|محاكاة التجربة)/,'أستكشف'],[/^(أختبر نفسي|سؤال من الكتاب|سؤال تحق)/,'أختبر نفسي'],[/^(الشرح|شرح|أقرأ|محاكاة|مقارنة|سؤال|جدول|آية|حديث|رسم|مثال|تجربة)/,'الشرح'],[/^(نشاط|إجابة النشاط)/,'نشاط الكتاب'],[/^(مراجعة الدرس|الملخص|ملخص|خريطة|المطويات|تدريب إضافي|تقويم الدرس|أفكر|العلوم والكتابة)/,'مراجعة الدرس'],[/^(التركيز على|أعمل كالعلماء|قراءة علمية|كتابة ?علمية|العلوم و|الرياضيات في|مهن)/,'إثراء من الكتاب'],[/^نموذج اختبار/,'نموذج اختبار'],[/^(مراجعة الفصل|التقويم الأدائي|تقويم الأداء)/,'مراجعة الفصل'],[/^تقويم ختامي/,'التقويم الختامي'],[/^بطاق. (ال)?خروج/,'بطاقة الخروج'],[/^(إثراء|عدسة)/,'إثراء اختياري']];
function sections(a,b){
  var G=[],cur=null; a=a||0; b=b==null?total-1:b;
  for(var i=a;i<=b;i++){ var s=slides[i],lx=s.getAttribute('data-lx'); if(i===0||i===total-1||lx==='open') continue; var t=s.querySelector('.head .tag'),n=null,x=strip(t?t.textContent:'');
    if(lx==='rev'||lx==='rec') n='أسترجع ما سبق'; else if(lx==='exit') n='بطاقة خروج الحصة'; else if(lx==='out') n='أهداف الدرس'; else if(lx) n='أطبّق وأستدل'; else if(s.getAttribute('data-bk')==='rres') n='نتيجتي في الفصل'; else if(s.classList.contains('science-plus')) n='إثراء اختياري';
    else for(var k=0;k<MAP.length;k++) if(MAP[k][0].test(x)){ n=MAP[k][1]; break; }
    if(!n) n=cur?cur.n:'التهيئة';
    if(!cur||cur.n!==n){ cur={n:n,a:i,c:0,g:!!lx&&!/^(out|rev|rec|exit)$/.test(lx)}; G.push(cur); } cur.c++; }
  /* دمج المقاطع القصيرة المتكررة */
  var O=[]; G.forEach(function(s){ var p=O[O.length-1]; if(p&&p.n===s.n){ p.c+=s.c; return; } if(p&&s.c<2&&!s.g&&/^(أختبر نفسي|نشاط الكتاب|إثراء اختياري|الشرح)$/.test(s.n)&&/^(الشرح|أختبر نفسي|نشاط الكتاب|أستكشف)$/.test(p.n)){ p.c+=s.c; return; } O.push(s); });
  return O; }
function A(href,label,sub,cls){ return '<a class="'+(cls||'')+'" href="'+esc(href)+'"><span>'+(sub?'<small>'+sub+'</small>':'')+esc(label)+'</span></a>'; }
function openMenu(){
  lastFocus=D.activeElement; stopSpeak(); var i=idx(),me=sesAt(i)||SES[0];
  var h='<nav id="lxMenu" role="dialog" aria-modal="true" aria-label="قائمة الدرس"><header><p>'+esc((cfg.gl||'')+(cfg.tl?' · '+cfg.tl:''))+'</p><h3>'+esc(cfg.title)+'</h3><p>'+esc(cfg.unit||'')+'</p><button type="button" class="x" data-c="x" aria-label="إغلاق القائمة">✕</button></header><div class="scr">';
  h+='<h4>حصص الدرس</h4><ul class="lxSes">'+SES.map(function(s){ var on=s===me,sec=on?sections(s.a,s.b):[],w=-1; sec.forEach(function(z,k){ if(z.a<=i) w=k; });
    return '<li class="'+(on?'now':'')+'"><button type="button" data-goh="'+s.n+'"><b>'+(s.n<5?ar(s.n):'✓')+'</b><span>'+(s.n<5?'الحصة '+HN[s.n]+': '+esc(s.t||''):'مراجعة الفصل')+'<small>'+ar(s.b-s.a+1)+' شريحة'+(s.p?' · كتاب الطالب '+esc(s.p):'')+'</small></span></button>'+(on?'<ul class="lxSec">'+sec.map(function(z,k){ return '<li><button type="button" data-go="'+z.a+'" class="'+(z.g?'gold ':'')+(k===w?'now':'')+'"><span>'+z.n+'</span><small>'+ar(z.a-s.a+1)+(z.c>1?' – '+ar(z.a-s.a+z.c):'')+'</small></button></li>'; }).join('')+'</ul>':'')+'</li>'; }).join('')+'</ul>';
  h+='<h4>التنقل</h4><div class="lxNav">'+(cfg.home?A(cfg.home,'الصفحة الرئيسة',''):'')+(cfg.grade?A(cfg.grade,'دروس الصف',''):'')+(cfg.prev?A(cfg.prev[1],cfg.prev[0],'الدرس السابق'):'')+(cfg.next?A(cfg.next[1],cfg.next[0],'الدرس التالي'):'')+(cfg.root?A(cfg.root+'bank/index.html?upto='+ID,'مراجعة تراكمية حتى هذا الدرس','بنك الأسئلة','wide'):'')+(core.length?'<button type="button" class="wide" data-c="'+(path==='core'?'full':'core')+'"><span><small>'+(path==='core'?'':ar(core.length)+' شريحة أساسية، قبل الاختبار أو بعد الإجازة')+'</small>'+(path==='core'?'العودة إلى الدرس كاملًا':'مراجعة سريعة للدرس')+'</span></button>':'')+'</div>';
  h+='<h4>أدوات</h4><div class="lxTools">'+
    '<button type="button" data-c="view"><span class="i">'+(reading()?'🖥':'📱')+'</span>'+(reading()?'عرض الشرائح':'وضع القراءة')+'</button>'+
    '<button type="button" data-c="ans"><span class="i">💡</span>'+(D.getElementById('bAns').textContent)+'</button>'+
    '<button type="button" data-c="try" class="'+(tryOn()?'on':'')+'"><span class="i">✍️</span>أحاول قبل الكشف</button>'+
    '<button type="button" data-c="say"><span class="i">🔊</span>استمع إلى الشريحة</button>'+
    '<button type="button" data-c="share"><span class="i">🔗</span>مشاركة ورمز QR</button>'+
    '<button type="button" data-c="ws"><span class="i">🖨</span>ورقة عمل</button>'+
    '<button type="button" data-c="plan"><span class="i">📋</span>خطة الحصص الأربع</button>'+
    (sesOf(5)?'<button type="button" data-c="rv" class="wide"><span class="i">🖨</span>ورقة مراجعة الفصل</button>':'')+
    '<button type="button" data-c="off"><span class="i">⬇️</span>حفظ بلا إنترنت</button>'+
    (reading()?'<button type="button" data-c="z-"><span class="i">أ−</span>خط أصغر</button><button type="button" data-c="z+"><span class="i">أ+</span>خط أكبر</button>':'<button type="button" data-c="t"><span class="i">⏱</span>مؤقّت النشاط</button><button type="button" data-c="p"><span class="i">🎲</span>اختيار طالب</button>')+'</div>';
  h+='<p class="lxFoot">إعداد: نايف المطيري<br>موقع تعليمي من إعداد معلم، غير رسمي.<br>لا يجمع الموقع أي بيانات عن الطلاب.</p></div></nav>';
  veil.innerHTML=h; veil.classList.add('on'); var x=veil.querySelector('.x'); x.focus();
  var nb=veil.querySelector('.lxSec .now'),sc=veil.querySelector('.scr'); if(nb&&sc&&nb.getBoundingClientRect().bottom>sc.getBoundingClientRect().bottom-40) nb.scrollIntoView({block:'center'});
}
LX.openMenu=openMenu;
veil.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('button'); if(!b) return;
  if(b.hasAttribute('data-goh')){ var hh=+b.getAttribute('data-goh'); closeAll(); goSes(hh); return; }
  if(b.hasAttribute('data-go')){ var n=+b.getAttribute('data-go'); closeAll(); jump(n); return; }
  var c=b.getAttribute('data-c'); if(!c) return;
  if(c==='x'){ closeAll(); return; }
  if(c==='try'){ ls('lxTry',tryOn()?'0':'1'); b.classList.toggle('on',tryOn()); say(tryOn()?'سيُطلب من الطالب أن يحاول قبل ظهور الإجابة':'تظهر الإجابة مباشرة'); return; }
  if(c==='z-'){ zoomRead(-0.1); return; } if(c==='z+'){ zoomRead(0.1); return; }
  if(c==='copy'){ copy(cfg.short||location.href); return; }
  closeAll();
  if(c==='full'||c==='core') setPath(c); else if(c==='view') setRead(!reading(),true); else if(c==='ans') D.getElementById('bAns').click(); else if(c==='say') speak();
  else if(c==='share') shareDlg(); else if(c==='ws'||c==='plan'||c==='rv') sheet(c); else if(c==='off') offline(); else if(c==='t'||c==='p') tool(c);
  if(c==='ans') setTimeout(moreChip,60);
});

/* ============ المشاركة ============ */
function copy(t){ function ok(){ say('نُسخ الرابط'); } if(navigator.clipboard&&W.isSecureContext) navigator.clipboard.writeText(t).then(ok,function(){ old(); }); else old();
  function old(){ var a=$('textarea'); a.value=t; a.style.position='fixed'; a.style.opacity='0'; D.body.appendChild(a); a.select(); try{ D.execCommand('copy'); ok(); }catch(e){} a.remove(); } }
function share(t){ if(navigator.share&&reading()) navigator.share({text:t}).catch(function(){}); else W.open('https://wa.me/?text='+encodeURIComponent(t),'_blank','noopener'); }
function shareDlg(){ lastFocus=bMenu; var u=cfg.short||location.href,t='درس «'+cfg.title+'» — علوم الصف '+(cfg.gn||'')+'، '+(cfg.tl||'')+'\n'+u;
  veil.innerHTML='<div class="lxDlg" role="dialog" aria-modal="true" aria-label="مشاركة الدرس"><header><p>رقم الدرس: '+ar(cfg.id||'')+'</p><h3>'+esc(cfg.title)+'</h3><button type="button" class="x" data-c="x" aria-label="إغلاق">✕</button></header><div class="in">'+(cfg.qr?'<img class="qr" alt="رمز استجابة سريعة للدرس" src="'+esc(cfg.qr)+'">':'')+'<div class="url">'+esc(u)+'</div><div class="rw"><button type="button" data-c="copy">نسخ الرابط</button><a href="https://wa.me/?text='+encodeURIComponent(t)+'" target="_blank" rel="noopener">إرسال بواتساب</a></div></div></div>';
  veil.classList.add('on'); veil.querySelector('.x').focus(); }

/* ============ الحفظ للعمل بلا إنترنت ============ */
function offline(){ if(!('serviceWorker' in navigator)){ say('هذا المتصفح لا يدعم الحفظ بلا إنترنت'); return; } say('يجري حفظ الدرس…',6000);
  navigator.serviceWorker.ready.then(function(r){ var u=[location.href.split('#')[0]]; all('link[rel="stylesheet"],script[src],img[src]').forEach(function(x){ var h=x.href||x.src; if(h&&h.indexOf(location.origin)===0) u.push(h); });
    ['fonts/naskh-arabic.woff2','fonts/naskh-latin.woff2'].forEach(function(f){ u.push(new URL('assets/learn/'+f,new URL(cfg.root||'./',location.href)).href); });
    var ch=new MessageChannel(); ch.port1.onmessage=function(m){ if(m.data.done) say(m.data.fail?'حُفظ الدرس، وتعذّر حفظ '+ar(m.data.fail)+' من الملفات':'حُفظ الدرس. يمكن فتحه الآن بلا إنترنت.',4200); }; r.active.postMessage({t:'save',urls:u},[ch.port2]); }).catch(function(){ say('تعذّر الحفظ'); }); }
if('serviceWorker' in navigator&&cfg.root&&/^http/.test(location.protocol)&&W.isSecureContext) W.addEventListener('load',function(){ navigator.serviceWorker.register(cfg.root+'sw.js',{scope:cfg.root}).catch(function(){}); });

/* ============ الطباعة ============ */
var pr=$('div'); pr.id='lxPrint'; D.body.appendChild(pr);
function qText(q){ var x=q.querySelector('.q').cloneNode(true); all('.lxLv',x).forEach(function(b){ b.remove(); }); return x.innerHTML.replace(/^\s*[٠-٩\d]+\s*[.\-)]\s*/,''); }
function extra(q){ var h=''; all('table,svg.lxFig',q).forEach(function(t){ h+=t.outerHTML; }); return h; }
function pick(){ var n=all('.lxQ[data-o]:not(.lxPrev)'),o=quizzes.filter(function(q){ return n.indexOf(q)<0; }); return o.slice(0,n.length>3?2:3).concat(n); }
function head(t){ return '<div class="hd"><div><h1>'+t+'</h1><p>'+esc(cfg.title)+' — '+esc(cfg.unit||'')+'</p></div><p style="text-align:left">علوم '+esc(cfg.gl||'')+'<br>'+esc(cfg.tl||'')+'</p></div>'; }
var FT='<p class="ft">'+esc(cfg.site||'بوابة العلوم')+' — إعداد: نايف المطيري · '+esc((cfg.short||'').replace(/^https?:\/\//,''))+'</p>';
function sheet(k){
  var outs=all('.lxOut li').map(function(li){ return {l:li.getAttribute('data-l'),t:li.querySelector('p').textContent}; }),mis=D.querySelector('.lxTalk'),up=D.querySelector('[data-lx="up"]'),fix=(D.querySelector('[data-lx="res"]')||D.body).getAttribute('data-fix')||'',home=D.querySelector('.lxHome'),qs=pick(),h='',L='أبجده';
  if(k==='ws'){
    h='<section class="pg">'+head('ورقة عمل')+'<div class="nm"><span>الاسم</span><span>الفصل</span><span>التاريخ</span></div>';
    h+='<h2>أختار الإجابة الصحيحة</h2>'+qs.map(function(q,i){ return '<div class="q"><b>'+ar(i+1)+'.</b> '+qText(q)+'<span class="lv">'+LV[q.getAttribute('data-lv')]+'</span>'+extra(q)+'<div class="op">'+all('.opt',q).map(function(o){ return '<span>'+esc(o.textContent)+'</span>'; }).join('')+'</div></div>'; }).join('');
    if(mis){ h+=cut('ورقة عمل — تابع')+'<h2>من المصيب؟ أذكر دليلي</h2><div class="q">'+all('.lxSay',mis).map(function(b){ return '<div>• '+esc(b.querySelector('.who').textContent.trim())+': '+esc(b.querySelector('.say').textContent)+'</div>'; }).join('')+'<div class="ln"></div><div class="ln"></div></div>'; }
    if(up){ h+='<h2>تحدٍّ</h2><div class="q">'+up.querySelector('.qa .q').innerHTML+'<div class="ln"></div><div class="ln"></div><div class="ln"></div></div>'; }
    h+=FT+'</section><section class="pg">'+head('نموذج الإجابة (للمعلم)')+'<table class="ky"><tr><th>السؤال</th><th>المستوى</th><th>الإجابة</th></tr>'+qs.map(function(q,i){ var o=q.querySelector('.opt[data-ok]'); return '<tr><td>'+ar(i+1)+'</td><td>'+LV[q.getAttribute('data-lv')]+'</td><td><b>'+esc(o?o.textContent:'')+'</b>'+(q.querySelector('.why')?' — '+q.querySelector('.why').innerHTML:'')+'</td></tr>'; }).join('')+'</table>';
    if(mis) h+='<h2>من المصيب؟</h2>'+all('p',mis.nextElementSibling).map(function(p){ return '<p>'+p.innerHTML+'</p>'; }).join('');
    if(up) h+='<h2>تحدٍّ</h2><p>'+(up.querySelector('.ans')?up.querySelector('.ans').innerHTML.replace(/<span class="lbl">.*?<\/span>/,''):'')+'</p>';
    h+=FT+'</section>';
  } else if(k==='rv') h=revSheet(L);
  else {
    var rg=function(x,y){ return y>x?ar(x+1)+' – '+ar(y+1):ar(x+1); };
    h='<section class="pg">'+head('خطة الدرس في أربع حصص'+(sesOf(5)?'، وحصة لمراجعة الفصل':''))+'<h2>نواتج التعلم</h2><ol>'+outs.map(function(o){ return '<li>'+esc(o.t)+' <span class="lv">('+LV[o.l]+')</span></li>'; }).join('')+'</ol><h2>سير الحصص (٤٥ دقيقة لكل حصة)</h2><table class="ses"><colgroup><col style="width:14%"><col style="width:26%"><col style="width:33%"><col style="width:27%"></colgroup><tr><th>الحصة</th><th>الموضوعات</th><th><div class="st"><span>المرحلة</span><b>الزمن</b><i>الشرائح</i></div></th><th>التقويم والواجب</th></tr>'+SES.map(function(z){
      var o=slides.filter(function(x){ return x.getAttribute('data-open')===String(z.n); })[0],x=slides.filter(function(y){ return y.getAttribute('data-exit')===String(z.n); })[0]; if(!o) return ''; var st=stages(z.n),hw=x&&x.querySelector('.lxHw p');
      return '<tr><td>'+sesName(z.n)+'<br>'+esc(z.t||'')+(z.p?'<br>'+esc(z.p):'')+'</td><td><ul>'+all('.lxGoals li',o).map(function(l){ return '<li>'+l.innerHTML+'</li>'; }).join('')+'</ul></td><td>'+all('.lxMin',o).map(function(m,q){ var a=st[q],e=st.slice(q+1).filter(function(v){ return v>a; })[0]; return '<div class="st"><span>'+esc(m.querySelector('span').textContent)+'</span><b>'+esc(m.querySelector('b').textContent.trim())+'</b><i>'+(a>0?rg(a,(e||z.b+1)-1):'')+'</i></div>'; }).join('')+'</td><td>'+(x?all('.quiz .q',x).map(function(q){ return '<div>• '+q.innerHTML+'</div>'; }).join('')+(hw?'<div>'+hw.innerHTML+'</div>':''):z.n===4?'أسئلة التطبيق والاستدلال، ثم «نتيجتي» وبطاقة الخروج.':'نموذج الاختبار، ثم «نتيجتي في الفصل».')+'</td></tr>'; }).join('')+'</table>';
    h+=cut('خطة الدرس: المعالجة والملاحظات');
    if(mis) h+='<h2>خطأ شائع أعالجه</h2><p>'+esc((mis.querySelector('.lxSay[data-ok="0"] .say')||{}).textContent||'')+'</p>'+all('p',mis.nextElementSibling).map(function(p){ return '<p>'+p.innerHTML+'</p>'; }).join('');
    h+='<h2>مراعاة الفروق</h2><table class="tm"><tr><th>مستوى الطالب</th><th>ما أقدّمه له</th></tr><tr><td>يحتاج إلى دعم</td><td>'+fix+'</td></tr><tr><td>قريب من التمكّن</td><td>يعيد أسئلة التطبيق، ويشرح لزميله سبب صحة إجابته.</td></tr><tr><td>متمكّن</td><td>'+(up?up.querySelector('.qa .q').innerHTML:'')+'</td></tr></table>';
    h+='<h2>ملاحظات بعد التنفيذ</h2>'+new Array(5).join('<div class="ln"></div>')+FT+'</section>';
  }
  pr.innerHTML=h; fitPages(); D.body.classList.add('lx-printing'); setTimeout(function(){ W.print(); },160);
}
/* ورقة مراجعة الفصل: إكمال، ثم اختيار من متعدد، ثم أسئلة قصيرة، ثم نموذج الإجابة */
function revSheet(L){
  var z=sesOf(5); if(!z) return ''; var S=slides.slice(z.a,z.b+1),fl=[],qa=[],h='<section class="pg">'+head('مراجعة الفصل')+'<div class="nm"><span>الاسم</span><span>الفصل</span><span>التاريخ</span></div>',n=0,lim=0,key='';
  S.forEach(function(s){ all('.bkFill li',s).forEach(function(l){ fl.push(l); }); if(!s.querySelector('.bkFill')) all('.qa',s).forEach(function(q){ if(!q.querySelector('table,svg,img')&&q.closest('.slide').querySelectorAll('table,svg,img').length===0) qa.push(q); }); });
  var gt=function(l){ var x=l.cloneNode(true); all('.bkGap',x).forEach(function(g){ g.outerHTML='……………………'; }); return x.textContent; };
  if(fl.length){ h+='<h2>أكمل بالكلمة المناسبة</h2><div class="bank">'+fl.map(function(l){ return l.querySelector('.bkGap').textContent; }).sort().map(function(w){ return '<span>'+esc(w)+'</span>'; }).join('')+'</div>'+fl.map(function(l){ n++; key+='<tr><td>'+ar(n)+'</td><td>'+esc(l.querySelector('.bkGap').textContent)+'</td></tr>'; return '<div class="q"><b>'+ar(n)+'.</b> '+esc(gt(l))+'</div>'; }).join(''); }
  if(revQ.length) h+='<h2>أختار الإجابة الصحيحة</h2>'+revQ.map(function(q){ n++; var o=q.querySelector('.opt[data-ok]'),w=q.querySelector('.why'); key+='<tr><td>'+ar(n)+'</td><td><b>'+esc(o?o.textContent:'')+'</b>'+(w?' — '+w.innerHTML:'')+'</td></tr>'; return '<div class="q"><b>'+ar(n)+'.</b> '+qText(q)+extra(q)+'<div class="op">'+all('.opt',q).map(function(x){ return '<span>'+esc(x.textContent)+'</span>'; }).join('')+'</div></div>'; }).join('');
  qa=qa.filter(function(q){ return q.textContent.length<420; }).slice(0,revQ.length>6?4:5);
  if(qa.length) h+=cut('مراجعة الفصل — تابع')+'<h2>أجيب بإيجاز</h2>'+qa.map(function(q){ n++; var a=q.querySelector('.ans').cloneNode(true); all('.lbl',a).forEach(function(x){ x.remove(); }); key+='<tr><td>'+ar(n)+'</td><td>'+a.innerHTML+'</td></tr>'; return '<div class="q"><b>'+ar(n)+'.</b> '+q.querySelector('.q').innerHTML.replace(/^\s*[٠-٩]+\s*[.–-]\s*/,'')+'<div class="ln"></div>'+(a.textContent.trim().length>55?'<div class="ln"></div>':'')+'</div>'; }).join('');
  return h+FT+'</section><section class="pg">'+head('مراجعة الفصل: نموذج الإجابة (للمعلم)')+'<table class="ky rv"><tr><th>السؤال</th><th>الإجابة</th></tr>'+key+'</table>'+FT+'</section>';
}
/* تضبط حجم الخط حتى تكتمل كل صفحة في ورقة واحدة، فإن صغر عن ١٠ نقاط انتقل الجزء الأخير إلى ظهر الورقة */
function fitPages(){ var H=1008; pr.classList.add('ms');
  function fit(g){ var f=11.5,c=g.querySelector('.cut'),n; g.style.fontSize=f+'pt'; while(g.offsetHeight>H&&f>10){ f-=0.25; g.style.fontSize=f+'pt'; }
    if(g.offsetHeight<=H){ if(c) c.remove(); return; }
    if(!c){ g.style.fontSize='11.5pt'; return; }
    n=$('section','pg'); n.innerHTML=head(c.getAttribute('data-t')); while(c.nextSibling) n.appendChild(c.nextSibling); c.remove(); all('.ln',n).forEach(function(l){ l.style.height='21pt'; });
    g.appendChild(n.querySelector('.ft').cloneNode(true)); g.parentNode.insertBefore(n,g.nextSibling); fit(g); fit(n); }
  all('.pg',pr).forEach(fit); pr.classList.remove('ms'); }
function cut(t){ return '<div class="cut" data-t="'+t+'"></div>'; }
W.addEventListener('afterprint',function(){ D.body.classList.remove('lx-printing'); });
LX.sheet=sheet;

/* ============ إتاحة الوصول ============ */
all(CLICKY).forEach(function(x){ if(/^(BUTTON|A|SUMMARY)$/.test(x.tagName)) return; if(!x.hasAttribute('role')) x.setAttribute('role','button'); if(!x.hasAttribute('tabindex')) x.setAttribute('tabindex','0'); });
all('.slide svg').forEach(function(v){ if(v.closest('svg')!==v||v.getAttribute('aria-hidden')==='true'||v.getAttribute('aria-label')||v.getAttribute('aria-labelledby')||v.querySelector('title')) return; if(v.closest('button')){ v.setAttribute('aria-hidden','true'); return; }
  var s=v.closest('.slide'),h=s&&s.querySelector('h2'); if(!v.querySelector('[role="button"]')) v.setAttribute('role','img'); v.setAttribute('aria-label','رسم توضيحي: '+(h?h.textContent.trim():cfg.title)); });

/* ============ شريحة الختام: الدرس التالي ============ */
(function(){ var e=slides[total-1]; if(!e||!e.classList.contains('endS')||e.querySelector('.lxBtns')) return; var b=$('div','lxBtns'); b.style.marginTop='34px';
  b.innerHTML=(cfg.next?'<a class="lxBtn alt" href="'+esc(cfg.next[1])+'">الدرس التالي: '+esc(cfg.next[0])+'</a>':'')+(cfg.root?'<a class="lxBtn alt" href="'+esc(cfg.root+'bank/index.html?upto='+ID)+'">مراجعة تراكمية</a>':'')+(cfg.grade?'<a class="lxBtn alt" href="'+esc(cfg.grade)+'">دروس الصف</a>':''); e.appendChild(b); })();

/* ============ البدء ============ */
if(wantRead()) setRead(true); else { labelBar(); PV.retune(); }
D.fonts&&D.fonts.ready&&D.fonts.ready.then(labelBar);
var hm=/^#h([1-5])$/.exec(location.hash||''),hs=hm?0:parseInt((location.hash||'').replace(/^#s?/,''),10);
if(hm&&sesOf(+hm[1])){ hs=1; goSes(+hm[1]); } else if(hs>0&&hs<=total) go(hs-1); else LX.onShow(idx());
W.addEventListener('hashchange',function(){ var m=/^#h([1-5])$/.exec(location.hash||''); if(m) goSes(+m[1]); });
(function(){ if(hs>0) return; var v; try{ v=JSON.parse(ls('lxPos:'+ID)); }catch(e){} if(!v||v[2]!==total||!(v[0]>2)||v[0]>=total-1||Date.now()-v[1]>21*864e5) return;
  /* أنهيت حصة؟ نقترح التي بعدها. وإلا فالمتابعة من موضع التوقف */
  var ls0=sesAt(v[0]),nx=ls0&&v[0]>=ls0.b?sesOf(ls0.n+1):null;
  if(nx){ var hb=D.querySelector('.lxHs [data-goh="'+nx.n+'"]'); if(hb) hb.classList.add('now'); }
  var t=$('div'); t.id='lxToast'; t.innerHTML='<span>'+(nx?'أنهيتَ '+sesName(ls0.n):ls0?'توقفتَ في '+sesName(ls0.n)+'، شريحة '+ar(v[0]-ls0.a+1):'توقفتَ عند الشريحة '+ar(v[0]+1))+'</span><button type="button">'+(nx?'ابدأ '+sesName(nx.n):'متابعة')+'</button><button type="button" class="g" aria-label="إغلاق">✕</button>'; D.body.appendChild(t); setTimeout(function(){ if(idx()===0) t.classList.add('on'); },700);
  function off(){ t.classList.remove('on'); } t.children[1].addEventListener('click',function(){ off(); if(nx) goSes(nx.n); else jump(v[0]); }); t.children[2].addEventListener('click',off); setTimeout(off,9000); D.addEventListener('keydown',off); })();
LX.setRead=setRead; LX.setPath=setPath; LX.tally=tally; LX.sections=sections; LX.core=core; LX.ready=true;
D.dispatchEvent(new CustomEvent('lx:ready'));
})();

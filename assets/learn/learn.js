/* ==========================================================
   منصة العلوم — نواتج التعلم، وضع القراءة، مسار الحصة، أدوات المعلم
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
function go(n){ nav.show(n); }
function say(t,ms){ PV.say(t,ms); }
var LV={k:'معرفة',a:'تطبيق',r:'استدلال'};
var cover=slides[0]; cfg.title=cfg.title||(cover.querySelector('h1')||{}).textContent||D.title;

/* بنود القوائم التي تجمع نصًّا وكلمات بارزة كانت تنقسم إلى أعمدة؛ نجمعها في سطر واحد متصل */
all('.slide ul.list>li').forEach(function(li){ if(li.childNodes.length<2||li.querySelector('.lxLi,button,input,svg')) return; var w=$('span','lxLi'); while(li.firstChild) w.appendChild(li.firstChild); li.appendChild(w); });

/* ============ مسار «حصة واحدة» ============ */
var core=[]; slides.forEach(function(s,i){ if(s.hasAttribute('data-core')) core.push(i); });
var path='full';
LX.step=function(i,d){
  if(path==='core'&&core.length){
    var k; if(d>0){ for(k=0;k<core.length;k++) if(core[k]>i) return core[k]; return i; }
    for(k=core.length-1;k>=0;k--) if(core[k]<i) return core[k]; return i;
  }
  return i+d;
};
function setPath(p,quiet){
  path=(p==='core'&&core.length)?'core':'full'; bar.classList.toggle('lx-core',path==='core');
  if(path==='core'&&core.indexOf(idx())<0){ var n=0; core.forEach(function(c){ if(c<=idx()) n=c; }); go(n); } else LX.onShow(idx());
  if(!quiet) say(path==='core'?'مسار «حصة واحدة»: '+ar(core.length)+' شريحة أساسية':'الدرس كاملًا: '+ar(total)+' شريحة');
}

/* ============ عند عرض كل شريحة ============ */
var counter=D.getElementById('counter'),posT=null;
LX.onShow=function(i){
  var s=slides[i], c;
  if(path==='core'){ c=core.indexOf(i); counter.textContent=reading()?ar(c+1)+' / '+ar(core.length):'حصة واحدة: '+ar(c+1)+' من '+ar(core.length);
    D.querySelector('#prog i').style.width=((c+1)/core.length*100)+'%';
    D.getElementById('bNext').disabled=(c===core.length-1); D.getElementById('bPrev').disabled=(c<=0);
  } else counter.textContent=reading()?ar(i+1)+' / '+ar(total):'الشريحة '+ar(i+1)+' من '+ar(total);
  var b=PV.bodyOf(s); if(b) b.scrollTop=0;
  if(reading()){ tuneRead(s); W.scrollTo(0,0); }
  if(s.getAttribute('data-lx')==='res') renderRes(s);
  stopSpeak(true); setTimeout(moreChip,60); setTimeout(moreChip,420);
  clearTimeout(posT); posT=setTimeout(function(){ if(i>1&&i<total-1){ ls('lxPos:'+ID,JSON.stringify([i,Date.now()])); ls('lxLast',String(ID)); } else if(i>=total-1) ls('lxPos:'+ID,null); },900);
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
var quizzes=all('.quiz:not(.lxPrev)'); /* أسئلة الاسترجاع من دروس سابقة لا تدخل في نتيجة هذا الدرس */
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
    if(!reading()){ var fb=q.querySelector('.fb'); if(fb) fb.textContent=o.hasAttribute('data-ok')?'✔ أحسنت!':'✖ الصحيحة بالأخضر'; }
    q.classList.add('done'); reveal(q.querySelector('.why')||q.querySelector('.fb')); return; }
  var a=t.closest('.ansBtn'); if(a){ var x=a.parentNode.querySelector('.ans'); setTimeout(function(){ if(x&&x.classList.contains('show')) reveal(x); else settle(); },20); return; }
  var s=t.closest('.lxSay'); if(s){ var w=s.parentNode; all('.lxSay',w).forEach(function(b){ var ok=b.getAttribute('data-ok')==='1'; b.classList.toggle('ok',ok); b.classList.toggle('no',b===s&&!ok); b.setAttribute('aria-pressed',b===s?'true':'false'); });
    w.classList.add('done'); reveal(w.nextElementSibling); }
});
function tally(){ var r={k:[0,0],a:[0,0],r:[0,0],n:0,ok:0}; for(var n in score){ var l=quizzes[n].getAttribute('data-lv')||'k'; r[l][1]++; r.n++; if(score[n]){ r[l][0]++; r.ok++; } } return r; }
function saveRes(){ var r=tally(); if(r.n<Math.min(4,quizzes.length)) return; ls('lxRes:'+ID,JSON.stringify({p:Math.round(r.ok/r.n*100),n:r.n,of:quizzes.length,d:Date.now()})); }
function cat(p){ return p>=80?['متمكّن','#1F8A5F']:p>=50?['قريب من التمكّن','#B7791F']:['يحتاج إلى دعم','#C0392B']; }
function resetQuiz(){ score={}; quizzes.forEach(function(q){ q.classList.remove('done'); all('.opt',q).forEach(function(o){ o.classList.remove('right','wrong'); }); var f=q.querySelector('.fb'); if(f) f.textContent=''; shuffleQuiz(q); });
  all('.lxTalk').forEach(function(w){ w.classList.remove('done'); all('.lxSay',w).forEach(function(b){ b.classList.remove('ok','no'); }); }); }
LX.resetQuiz=resetQuiz;

/* ============ شريحة «نتيجتي» ============ */
function firstQuizSlide(){ for(var i=0;i<slides.length;i++) if(slides[i].querySelector('.quiz:not(.lxPrev)')) return i; return 0; }
function firstExplain(){ for(var i=0;i<slides.length;i++){ var t=slides[i].querySelector('.head .tag'); if(t&&/^(ال)?شرح/.test(strip(t.textContent))) return i; } return 1; }
function renderRes(s){
  var box=s.querySelector('.lxResBox'); if(!box) return; var r=tally(),tot=quizzes.length;
  if(!r.n){ box.innerHTML='<div class="lxNext"><b>لم تبدأ بعد.</b> أجب عن أسئلة التقويم وأسئلة التطبيق والاستدلال، ثم عُد إلى هذه الشريحة لترى مستواك في كل مهارة وما خطوتك التالية.</div><div class="lxBtns"><button type="button" class="lxBtn" data-act="start">ابدأ الأسئلة</button></div>'; }
  else{
    var p=Math.round(r.ok/r.n*100),c=cat(p),C=2*Math.PI*88,h='<div class="lxRes"><div class="lxRing"><svg class="keep" viewBox="0 0 220 220" role="img" aria-label="النسبة '+ar(p)+' في المئة"><circle cx="110" cy="110" r="88" fill="none" stroke="#E6E9EE" stroke-width="22"/><circle cx="110" cy="110" r="88" fill="none" stroke="'+c[1]+'" stroke-width="22" stroke-linecap="'+(p?'round':'butt')+'" stroke-dasharray="'+(C*p/100).toFixed(1)+' '+C.toFixed(1)+'" transform="rotate(-90 110 110)"/><text x="110" y="126" text-anchor="middle" direction="rtl" font-size="50" font-weight="700" fill="'+c[1]+'">'+ar(p)+'٪</text></svg><span class="cat" style="color:'+c[1]+'">'+c[0]+'</span></div><div class="lxBars">';
    ['k','a','r'].forEach(function(l){ if(!r[l][1]) return; h+='<div class="lxBar '+l+'"><span class="lxLv '+l+'">'+LV[l]+'</span><i><b style="width:'+Math.round(r[l][0]/r[l][1]*100)+'%"></b></i><span class="n">'+ar(r[l][0])+' من '+ar(r[l][1])+'</span></div>'; });
    if(r.n<tot) h+='<div class="lxPriv">أجبتَ عن '+ar(r.n)+' من '+ar(tot)+(tot%100>=3&&tot%100<=10?' أسئلة':' سؤالًا')+'. أكمل الباقي لتكون النتيجة أدقّ.</div>';
    h+='</div></div>';
    var fix=s.getAttribute('data-fix'),up=p>=80;
    h+='<div class="lxNext">'+(up?'<b>أحسنت!</b> انتقل إلى شريحة «تحدٍّ» أو إلى الدرس التالي.':'<b>خطوتك التالية:</b> '+(fix?fix+' ':'')+'ثم أعد المحاولة.')+'</div>';
    h+='<div class="lxBtns">'+(up?'<button type="button" class="lxBtn" data-act="up">شريحة التحدي</button>':'<button type="button" class="lxBtn" data-act="exp">أراجع الشرح</button>')+'<button type="button" class="lxBtn alt" data-act="retry">أعيد المحاولة</button><button type="button" class="lxBtn alt" data-act="send">أرسل نتيجتي للمعلم</button></div>';
    box.innerHTML=h;
  }
  if(reading()) tuneRead(s); else { s.removeAttribute('data-pvf'); if(s.classList.contains('on')) PV.tune(s); } setTimeout(moreChip,60);
}
stage.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('[data-act]'); if(!b) return; var a=b.getAttribute('data-act');
  if(a==='start'||a==='retry'){ if(a==='retry') resetQuiz(); jump(firstQuizSlide()); }
  else if(a==='exp') jump(firstExplain());
  else if(a==='up'){ for(var i=0;i<slides.length;i++) if(slides[i].getAttribute('data-lx')==='up'){ jump(i); break; } }
  else if(a==='send'){ var r=tally(),p=Math.round(r.ok/r.n*100); share('أنهيت درس «'+cfg.title+'» — علوم الصف '+(cfg.gn||'')+'.\nنتيجتي: '+ar(r.ok)+' من '+ar(r.n)+' ('+cat(p)[0]+').\nاسمي: ........\n'+(cfg.short||location.href.split('#')[0])); }
});
function jump(i){ if(path==='core'&&core.indexOf(i)<0) setPath('full',true); go(i); }
LX.jump=jump;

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
  var s=active(),bl=PV.blocksOf(s).filter(function(b){ return clean(b.textContent).length>1&&!b.closest('button.ansBtn,.lxLv'); }),me={stop:false},i=0; spk=me; bSay.classList.add('pv-on'); bSay.setAttribute('aria-pressed','true');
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
function labelBar(){ var r=reading(),a=D.getElementById('bAns'); bMenu.innerHTML=r?'☰':'☰ <span>القائمة</span>'; D.getElementById('bPrev').innerHTML=r?'السابق':'&#9654; السابق'; D.getElementById('bNext').innerHTML=r?'التالي':'التالي &#9664;';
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
function sections(){
  var G=[],cur=null,MAP=[[/^(الأهداف|أهداف التعلم|موقع الدرس|نواتج التعلم)$/,'أهداف الدرس'],[/^(التهيئة|تمهيد|أنظر وأتساءل|معرفة سابقة|المعرفة السابقة|المفردات|مفردات|الفكرة الرئيسة|مهارة القراءة|افتتاحية)/,'التهيئة والمفردات'],[/^(أستكشف|نشاط استقصائي|السلامة|أستخلص|محاكاة التجربة)/,'أستكشف'],[/^(الشرح|شرح|أقرأ|محاكاة|مقارنة|سؤال|جدول|آية|حديث|رسم|مثال|تجربة)/,'الشرح'],[/^(نشاط|إجابة النشاط|أعمل كالعلماء|التركيز على المهارات)/,'نشاط'],[/^(أختبر نفسي|مراجعة الدرس|الملخص|ملخص|خريطة|المطويات|تدريب إضافي|تقويم الدرس|أفكر|العلوم و|كتابة|قراءة علمية)/,'مراجعة الدرس'],[/^(مراجعة الفصل|نموذج اختبار|التقويم الأدائي|تقويم الأداء)/,'مراجعة الفصل'],[/^تقويم ختامي/,'التقويم الختامي'],[/^بطاق. (ال)?خروج/,'بطاقة الخروج'],[/^(إثراء|عدسة)/,'إثراء اختياري']];
  slides.forEach(function(s,i){ if(i===0||i===slides.length-1) return; var t=s.querySelector('.head .tag'),n=null,x=strip(t?t.textContent:''),lx=s.getAttribute('data-lx');
    if(lx==='rev') n='أسترجع ما سبق'; else if(lx&&lx!=='out') n='أطبّق وأستدل'; else if(s.classList.contains('science-plus')) n='إثراء اختياري';
    else for(var k=0;k<MAP.length;k++) if(MAP[k][0].test(x)){ n=MAP[k][1]; break; }
    if(!n) n=cur?cur.n:'التهيئة والمفردات';
    if(!cur||cur.n!==n){ cur={n:n,a:i,c:0,g:lx&&lx!=='out'&&lx!=='rev'}; G.push(cur); } cur.c++; });
  /* دمج المقاطع القصيرة المتكررة */
  var O=[]; G.forEach(function(s){ var p=O[O.length-1]; if(p&&s.c<2&&!s.g&&!/التقويم|الخروج|أستكشف|مراجعة الفصل|أسترجع|أهداف/.test(s.n)){ p.c+=s.c; return; } if(p&&p.n===s.n){ p.c+=s.c; return; } O.push(s); });
  return O; }
function A(href,label,sub,cls){ return '<a class="'+(cls||'')+'" href="'+esc(href)+'"><span>'+(sub?'<small>'+sub+'</small>':'')+esc(label)+'</span></a>'; }
function openMenu(){
  lastFocus=D.activeElement; stopSpeak(); var i=idx(),sec=sections(),now=-1; sec.forEach(function(s,k){ if(s.a<=i) now=k; });
  var h='<nav id="lxMenu" role="dialog" aria-modal="true" aria-label="قائمة الدرس"><header><p>'+esc((cfg.gl||'')+(cfg.tl?' · '+cfg.tl:''))+'</p><h3>'+esc(cfg.title)+'</h3><p>'+esc(cfg.unit||'')+'</p><button type="button" class="x" data-c="x" aria-label="إغلاق القائمة">✕</button></header><div class="scr">';
  h+='<h4>التنقل</h4><div class="lxNav">'+(cfg.home?A(cfg.home,'الصفحة الرئيسة',''):'')+(cfg.grade?A(cfg.grade,'دروس الصف',''):'')+(cfg.prev?A(cfg.prev[1],cfg.prev[0],'الدرس السابق'):'')+(cfg.next?A(cfg.next[1],cfg.next[0],'الدرس التالي'):'')+(cfg.root?A(cfg.root+'bank/index.html?upto='+ID,'مراجعة تراكمية حتى هذا الدرس','بنك الأسئلة','wide'):'')+'</div>';
  if(core.length) h+='<h4>مسار العرض</h4><div class="lxSeg"><button type="button" data-c="full" class="'+(path==='full'?'on':'')+'">الدرس كاملًا<small>'+ar(total)+' شريحة</small></button><button type="button" data-c="core" class="'+(path==='core'?'on':'')+'">حصة واحدة<small>'+ar(core.length)+' شريحة</small></button></div>';
  h+='<h4>أقسام الدرس</h4><ul class="lxSec">'+sec.map(function(s,k){ return '<li><button type="button" data-go="'+s.a+'" class="'+(s.g?'gold ':'')+(k===now?'now':'')+'"><span>'+s.n+'</span><small>'+ar(s.a+1)+(s.c>1?' – '+ar(s.a+s.c):'')+'</small></button></li>'; }).join('')+'</ul>';
  h+='<h4>أدوات</h4><div class="lxTools">'+
    '<button type="button" data-c="view"><span class="i">'+(reading()?'🖥':'📱')+'</span>'+(reading()?'عرض الشرائح':'وضع القراءة')+'</button>'+
    '<button type="button" data-c="ans"><span class="i">💡</span>'+(D.getElementById('bAns').textContent)+'</button>'+
    '<button type="button" data-c="try" class="'+(tryOn()?'on':'')+'"><span class="i">✍️</span>أحاول قبل الكشف</button>'+
    '<button type="button" data-c="say"><span class="i">🔊</span>استمع إلى الشريحة</button>'+
    '<button type="button" data-c="share"><span class="i">🔗</span>مشاركة ورمز QR</button>'+
    '<button type="button" data-c="ws"><span class="i">🖨</span>ورقة عمل</button>'+
    '<button type="button" data-c="plan"><span class="i">📋</span>خطة الحصة</button>'+
    '<button type="button" data-c="off"><span class="i">⬇️</span>حفظ بلا إنترنت</button>'+
    (reading()?'<button type="button" data-c="z-"><span class="i">أ−</span>خط أصغر</button><button type="button" data-c="z+"><span class="i">أ+</span>خط أكبر</button>':'<button type="button" data-c="t"><span class="i">⏱</span>مؤقّت النشاط</button><button type="button" data-c="p"><span class="i">🎲</span>اختيار طالب</button>')+'</div>';
  h+='<p class="lxFoot">إعداد: نايف المطيري<br>موقع تعليمي من إعداد معلم، غير رسمي.<br>لا يجمع الموقع أي بيانات عن الطلاب.</p></div></nav>';
  veil.innerHTML=h; veil.classList.add('on'); var x=veil.querySelector('.x'); x.focus();
  var nb=veil.querySelector('.lxSec .now'); if(nb&&nb.scrollIntoView&&now>4) nb.scrollIntoView({block:'center'});
}
LX.openMenu=openMenu;
veil.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('button'); if(!b) return;
  if(b.hasAttribute('data-go')){ var n=+b.getAttribute('data-go'); closeAll(); jump(n); return; }
  var c=b.getAttribute('data-c'); if(!c) return;
  if(c==='x'){ closeAll(); return; }
  if(c==='try'){ ls('lxTry',tryOn()?'0':'1'); b.classList.toggle('on',tryOn()); say(tryOn()?'سيُطلب من الطالب أن يحاول قبل ظهور الإجابة':'تظهر الإجابة مباشرة'); return; }
  if(c==='z-'){ zoomRead(-0.1); return; } if(c==='z+'){ zoomRead(0.1); return; }
  if(c==='copy'){ copy(cfg.short||location.href); return; }
  closeAll();
  if(c==='full'||c==='core') setPath(c); else if(c==='view') setRead(!reading(),true); else if(c==='ans') D.getElementById('bAns').click(); else if(c==='say') speak();
  else if(c==='share') shareDlg(); else if(c==='ws'||c==='plan') sheet(c); else if(c==='off') offline(); else if(c==='t'||c==='p') tool(c);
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
function pick(){ var n=all('.lxQ:not(.lxPrev)'),o=quizzes.filter(function(q){ return n.indexOf(q)<0; }); return o.slice(0,n.length>3?2:3).concat(n); }
function head(t){ return '<div class="hd"><div><h1>'+t+'</h1><p>'+esc(cfg.title)+' — '+esc(cfg.unit||'')+'</p></div><p style="text-align:left">علوم '+esc(cfg.gl||'')+'<br>'+esc(cfg.tl||'')+'</p></div>'; }
var FT='<p class="ft">'+esc(cfg.site||'منصة العلوم')+' — إعداد: نايف المطيري · '+esc((cfg.short||'').replace(/^https?:\/\//,''))+'</p>';
function sheet(k){
  var outs=all('.lxOut li').map(function(li){ return {l:li.getAttribute('data-l'),t:li.querySelector('p').textContent}; }),mis=D.querySelector('.lxTalk'),up=D.querySelector('[data-lx="up"]'),fix=(D.querySelector('[data-lx="res"]')||D.body).getAttribute('data-fix')||'',home=D.querySelector('.lxHome'),qs=pick(),h='',L='أبجده';
  if(k==='ws'){
    h='<section class="pg">'+head('ورقة عمل')+'<div class="nm"><span>الاسم</span><span>الفصل</span><span>التاريخ</span></div>';
    h+='<h2>أختار الإجابة الصحيحة</h2>'+qs.map(function(q,i){ return '<div class="q"><b>'+ar(i+1)+'.</b> '+qText(q)+'<span class="lv">'+LV[q.getAttribute('data-lv')]+'</span>'+extra(q)+'<div class="op">'+all('.opt',q).map(function(o){ return '<span>'+esc(o.textContent)+'</span>'; }).join('')+'</div></div>'; }).join('');
    if(mis){ h+='<h2>من المصيب؟ أذكر دليلي</h2><div class="q">'+all('.lxSay',mis).map(function(b){ return '<div>• '+esc(b.querySelector('.who').textContent.trim())+': '+esc(b.querySelector('.say').textContent)+'</div>'; }).join('')+'<div class="ln"></div><div class="ln"></div></div>'; }
    if(up){ h+='<h2>تحدٍّ</h2><div class="q">'+up.querySelector('.qa .q').innerHTML+'<div class="ln"></div><div class="ln"></div><div class="ln"></div></div>'; }
    h+=FT+'</section><section class="pg">'+head('نموذج الإجابة (للمعلم)')+'<table class="ky"><tr><th>السؤال</th><th>المستوى</th><th>الإجابة</th></tr>'+qs.map(function(q,i){ var o=q.querySelector('.opt[data-ok]'); return '<tr><td>'+ar(i+1)+'</td><td>'+LV[q.getAttribute('data-lv')]+'</td><td><b>'+esc(o?o.textContent:'')+'</b>'+(q.querySelector('.why')?' — '+q.querySelector('.why').innerHTML:'')+'</td></tr>'; }).join('')+'</table>';
    if(mis) h+='<h2>من المصيب؟</h2>'+all('p',mis.nextElementSibling).map(function(p){ return '<p>'+p.innerHTML+'</p>'; }).join('');
    if(up) h+='<h2>تحدٍّ</h2><p>'+(up.querySelector('.ans')?up.querySelector('.ans').innerHTML.replace(/<span class="lbl">.*?<\/span>/,''):'')+'</p>';
    h+=FT+'</section>';
  } else {
    var c=core.map(function(i){ var t=slides[i].querySelector('.head h2'); return {i:i,p:slides[i].getAttribute('data-core'),t:t?t.textContent.trim():''}; }),PH={o:['التهيئة ونواتج التعلم','٧ د'],e:['الاستكشاف','٨ د'],x:['الشرح والتفسير','١٣ د'],p:['التطبيق والتحقق من الفهم','١٢ د'],c:['الغلق والتقويم','٥ د']};
    h='<section class="pg">'+head('خطة حصة (٤٥ دقيقة)')+'<h2>نواتج التعلم</h2><ol>'+outs.map(function(o){ return '<li>'+esc(o.t)+' <span class="lv">('+LV[o.l]+')</span></li>'; }).join('')+'</ol><h2>سير الحصة</h2><table class="tm"><tr><th>المرحلة</th><th>الزمن</th><th>الشرائح</th></tr>'+['o','e','x','p','c'].map(function(p){ var r=c.filter(function(z){ return z.p===p&&z.t; }); if(!r.length) return ''; return '<tr><td>'+PH[p][0]+'</td><td>'+PH[p][1]+'</td><td>'+r.map(function(z){ return ar(z.i+1)+'. '+esc(z.t); }).join('، ')+'</td></tr>'; }).join('')+'</table>';
    if(mis) h+='<h2>خطأ شائع أعالجه</h2><p>'+esc((mis.querySelector('.lxSay[data-ok="0"] .say')||{}).textContent||'')+'</p>'+all('p',mis.nextElementSibling).map(function(p){ return '<p>'+p.innerHTML+'</p>'; }).join('');
    h+='<h2>التقويم والمعالجة</h2><table class="tm"><tr><th>مستوى الطالب</th><th>ما أقدّمه له</th></tr><tr><td>يحتاج إلى دعم</td><td>'+fix+'</td></tr><tr><td>قريب من التمكّن</td><td>يعيد أسئلة التطبيق، ويشرح لزميله سبب صحة إجابته.</td></tr><tr><td>متمكّن</td><td>'+(up?up.querySelector('.qa .q').innerHTML:'')+'</td></tr></table>';
    if(home) h+='<h2>امتداد التعلم في المنزل</h2>'+all('p',home).map(function(p){ return '<p>'+p.innerHTML+'</p>'; }).join('');
    h+='<h2>ملاحظات بعد التنفيذ</h2><div class="ln"></div><div class="ln"></div>'+FT+'</section>';
  }
  pr.innerHTML=h; fitPages(); D.body.classList.add('lx-printing'); setTimeout(function(){ W.print(); },160);
}
/* تضبط حجم الخط حتى تكتمل كل صفحة في ورقة واحدة */
function fitPages(){ pr.classList.add('ms'); all('.pg',pr).forEach(function(g){ var f=11.5; g.style.fontSize=f+'pt'; while(g.offsetHeight>1020&&f>8.6){ f-=0.25; g.style.fontSize=f+'pt'; } }); pr.classList.remove('ms'); }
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
var hs=parseInt((location.hash||'').replace(/^#s?/,''),10);
if(hs>0&&hs<=total) go(hs-1); else LX.onShow(idx());
(function(){ if(hs>0) return; var v; try{ v=JSON.parse(ls('lxPos:'+ID)); }catch(e){} if(!v||!(v[0]>2)||v[0]>=total-1||Date.now()-v[1]>12*864e5) return;
  var t=$('div'); t.id='lxToast'; t.innerHTML='<span>توقفتَ عند الشريحة '+ar(v[0]+1)+'</span><button type="button">متابعة</button><button type="button" class="g" aria-label="إغلاق">✕</button>'; D.body.appendChild(t); setTimeout(function(){ if(idx()===0) t.classList.add('on'); },700);
  function off(){ t.classList.remove('on'); } t.children[1].addEventListener('click',function(){ off(); jump(v[0]); }); t.children[2].addEventListener('click',off); setTimeout(off,9000); D.addEventListener('keydown',off); })();
LX.setRead=setRead; LX.setPath=setPath; LX.tally=tally; LX.sections=sections; LX.core=core; LX.ready=true;
D.dispatchEvent(new CustomEvent('lx:ready'));
})();

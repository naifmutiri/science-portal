/* ==========================================================
   بوابة العلوم — بنك الأسئلة: تدريب، واختبار، وورقة مطبوعة
   لا يُرسل شيئًا إلى أي خادم: النتائج تبقى في متصفح الجهاز.
   إعداد: نايف المطيري
   ========================================================== */
(function(){"use strict";
var D=document,W=window,E=function(i){ return D.getElementById(i); },ROOT=D.body.getAttribute('data-root')||'../';
var LV={k:'معرفة',a:'تطبيق',r:'استدلال'},GN=['','الأول','الثاني','الثالث','الرابع','الخامس','السادس'],LET=['أ','ب','ج','د','هـ','و'];
var COL={1:['#8E6BA8','#5F4275','#F3EDF8'],2:['#D9524A','#8E2F29','#FBEDEC'],3:['#DD8E22','#8C5709','#FDF2E1'],4:['#5E9E1E','#3B650F','#EFF7E5'],5:['#3E9A8A','#245F55','#E9F5F2'],6:['#9C7B4A','#634C2E','#F6F1E8']};
var MIX={k:0.35,a:0.40,r:0.25},LAST=/(مما سبق|جميع ما|كل ما سبق|^لا شيء|^متساوي|لا يمكن المعرفة|^لا أحد|لا هذا ولا ذاك|^كلها|^لا يوجد)/;
function ar(n){ return String(n).replace(/\d/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; }).replace('.','٫'); }
function en(s){ return String(s||'').replace(/[٠-٩]/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'.indexOf(d); }); }
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function plain(h){ return String(h||'').replace(/<[^>]+>/g,'').replace(/[\u064B-\u0652\u0670\u0640]/g,'').trim(); }
function cnt(n,one,two,few,many,base){ if(n===1) return one; if(n===2) return two; var m=n%100; return ar(n)+' '+(m>=3&&m<=10?few:m>=11?many:base); }
function qs(n){ return cnt(n,'سؤال واحد','سؤالان','أسئلة','سؤالًا','سؤال'); }
function ls(n){ return cnt(n,'درس واحد','درسان','دروس','درسًا','درس'); }
function mem(k,v){ try{ if(v===undefined) return localStorage.getItem(k); localStorage.setItem(k,v); }catch(e){} return null; }
function mix(a){ for(var i=a.length-1;i>0;i--){ var j=Math.floor(Math.random()*(i+1)),t=a[i]; a[i]=a[j]; a[j]=t; } return a; }
function all(s,r){ return [].slice.call((r||D).querySelectorAll(s)); }
var ICN={x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',say:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4Zm12.500 0a4 4 0 0 1 0 6m2.500-8.500a8 8 0 0 1 0 11"/></svg>'};

/* ============ الحالة والبيانات ============ */
/* الفصل الافتراضي بحسب تاريخ اليوم */
var now=new Date(),TERM=(now.getMonth()>=7||(now.getMonth()===0&&now.getDate()<17))?1:2;
var S={g:0,t:TERM,ids:{},lv:{k:true,a:true,r:true},n:10,upto:''},DATA={},cur=null;
function load(g,cb){ if(DATA[g]){ cb(DATA[g]); return; } E('fL').innerHTML='<p class="notice">يجري تحميل الدروس…</p>';
  var s=D.createElement('script'); s.src=ROOT+'bank/data/g'+g+'.js?v=6'; s.onload=function(){ DATA[g]=W.LXD[g]; cb(DATA[g]); }; s.onerror=function(){ s.remove(); E('fL').innerHTML='<p class="notice">تعذّر تحميل الأسئلة. تأكد من الاتصال، ثم اختر الصف مرة أخرى.</p>'; }; D.head.appendChild(s); }
function lessons(){ return cur?cur.L.filter(function(x){ return S.ids[x.id]; }):[]; }
function pool(){ var P=[]; lessons().forEach(function(x){ x.q.forEach(function(q,i){ if(S.lv[q[0]]) P.push({L:x,i:i,l:q[0],q:q[1],f:q[2],o:q[3],r:q[4],w:q[5]}); }); }); return P; }
function key(q){ return q.L.id+':'+q.i; }
/* اختيار متوازن: حصة لكل مستوى، ثم دور على الدروس حتى تتوزع الأسئلة */
function choose(n,not){
  var P=pool().filter(function(q){ return !not||!not[key(q)]; }),by={k:[],a:[],r:[]},w=E('fW').checked,use=['k','a','r'].filter(function(l){ return S.lv[l]; }),out=[],want={},sum=0,recent=S.upto?lessons().map(function(x){ return x.id; }).reverse():null;
  use.forEach(function(l){ var G={},ids=[]; mix(P.filter(function(q){ return q.l===l; })).forEach(function(q){ if(!G[q.L.id]){ G[q.L.id]=[]; ids.push(q.L.id); } G[q.L.id].push(q); }); if(recent) ids.sort(function(a,b){ return recent.indexOf(a)-recent.indexOf(b); }); else mix(ids);
    var go=true; while(go){ go=false; ids.forEach(function(i){ if(G[i].length){ by[l].push(G[i].pop()); go=true; } }); } });
  use.forEach(function(l){ sum+=w?MIX[l]:by[l].length; });
  var left=n; use.forEach(function(l){ var c=Math.min(by[l].length,Math.floor(n*(w?MIX[l]:by[l].length)/(sum||1))); want[l]=c; left-=c; });
  var order=use.slice().sort(function(a,b){ return (w?MIX[b]-MIX[a]:by[b].length-by[a].length); }),g=60; while(left>0&&g--){ var moved=false; order.forEach(function(l){ if(left>0&&want[l]<by[l].length){ want[l]++; left--; moved=true; } }); if(!moved) break; }
  use.forEach(function(l){ out=out.concat(by[l].slice(0,want[l])); }); return out; }
function prep(q){ var a=[],z=[]; q.o.forEach(function(t,k){ (LAST.test(plain(t))?z:a).push(k); }); var ord=mix(a).concat(z); return {q:q,ord:ord,ok:ord.indexOf(q.r),pick:-1}; }

/* ============ شاشة الإعداد ============ */
function chips(box,items,now,fn,multi){ box.innerHTML=items.map(function(x){ var on=multi?now[x[0]]:String(now)===String(x[0]); return '<button type="button" class="chip'+(x[2]?' '+x[2]:'')+'" data-v="'+x[0]+'" '+(multi?'aria-pressed="'+!!on+'"':'role="radio" aria-checked="'+!!on+'"')+'>'+x[1]+'</button>'; }).join('');
  box.onclick=function(e){ var b=e.target.closest('.chip'); if(b) fn(b.getAttribute('data-v')); }; }
function theme(g){ var c=COL[g]||COL[4],r=D.documentElement.style; r.setProperty('--g',c[0]); r.setProperty('--g-dark',c[1]); r.setProperty('--g-light',c[2]); D.body.classList.toggle('young',g>0&&g<=2); }
function drawTop(){
  chips(E('fG'),[1,2,3,4,5,6].map(function(g){ return [g,GN[g]]; }),S.g,function(v){ setGrade(+v); });
  chips(E('fT'),[[1,'الأول'],[2,'الثاني'],[0,'كلاهما']],S.t,function(v){ S.t=+v; S.upto=''; selectAll(); drawTop(); drawList(); });
  chips(E('fV'),[['k','معرفة','lk'],['a','تطبيق','la'],['r','استدلال','lr']],S.lv,function(v){ S.lv[v]=!S.lv[v]; if(!S.lv.k&&!S.lv.a&&!S.lv.r) S.lv[v]=true; drawTop(); side(); },true);
  chips(E('fN'),[5,10,15,20,30].map(function(n){ return [n,qs(n)]; }),S.n,function(v){ S.n=+v; drawTop(); side(); });
}
function selectAll(){ S.ids={}; if(cur) cur.L.forEach(function(x){ if(!S.t||x.t===S.t) S.ids[x.id]=1; }); }
function setGrade(g,ids,then){ S.g=g; theme(g); drawTop(); load(g,function(d){ cur=d; S.ids={}; if(ids){ ids.forEach(function(i){ S.ids[i]=1; }); } else { S.upto=''; selectAll(); } drawTop(); drawList(); mem('lxBankG',String(g)); if(then) then(); }); }
function drawList(){
  if(!cur) return; var U=[],h=''; cur.L.forEach(function(x){ if(S.t&&x.t!==S.t) return; var k=x.t+'|'+x.u,u=U[U.length-1]; if(!u||u.k!==k){ u={k:k,t:x.t,u:x.u,L:[]}; U.push(u); } u.L.push(x); });
  U.forEach(function(u,i){ var on=u.L.filter(function(x){ return S.ids[x.id]; }).length;
    h+='<details class="unit" '+(on&&on<u.L.length||U.length<3?'open':'')+'><summary><label class="ck"><input type="checkbox" data-u="'+i+'" '+(on===u.L.length?'checked':'')+' data-half="'+(on&&on<u.L.length?1:0)+'"><span>'+esc(u.u)+'</span></label><small>'+(S.t?'':'الفصل '+GN[u.t]+' · ')+ar(on)+' من '+ar(u.L.length)+'</small></summary><ul>'+u.L.map(function(x){ return '<li><label class="ck"><input type="checkbox" data-l="'+x.id+'" '+(S.ids[x.id]?'checked':'')+'><span>'+esc(x.ti)+'</span></label><small>'+qs(x.q.length)+'</small></li>'; }).join('')+'</ul></details>'; });
  var b=E('fL'); b.innerHTML=h; b._U=U; all('input[data-half="1"]',b).forEach(function(c){ c.indeterminate=true; }); side(); }
E('fL').addEventListener('change',function(e){ var c=e.target,u=c.getAttribute('data-u'),l=c.getAttribute('data-l'),op=all('details',this).map(function(d){ return d.open; }); S.upto='';
  if(u!==null) this._U[+u].L.forEach(function(x){ if(c.checked) S.ids[x.id]=1; else delete S.ids[x.id]; }); else if(l){ if(c.checked) S.ids[l]=1; else delete S.ids[l]; }
  drawList(); all('details',this).forEach(function(d,i){ d.open=op[i]; }); });
E('fL').addEventListener('click',function(e){ if(e.target.closest('.ck')) e.stopPropagation(); });
E('pAll').onclick=function(){ S.upto=''; selectAll(); drawList(); }; E('pNone').onclick=function(){ S.upto=''; S.ids={}; drawList(); }; E('fW').onchange=side;
function side(){
  var L=lessons(),P=pool(),c={k:0,a:0,r:0}; L.forEach(function(x){ x.q.forEach(function(q){ c[q[0]]++; }); });
  E('sMain').innerHTML=!cur?'لم يُحدَّد الصف بعد':(S.upto&&L.length?'مراجعة تراكمية حتى درس «'+esc(plain(L[L.length-1].ti))+'»<br>':'')+'علوم الصف '+GN[S.g]+'<br><b>'+(L.length?ls(L.length):'لا دروس محددة')+'</b>'+(L.length?'، والمتاح '+qs(P.length):'');
  var m=Math.max(c.k,c.a,c.r,1); E('sBars').innerHTML=L.length?['k','a','r'].map(function(l){ return '<div class="mb '+l+(S.lv[l]?'':' off')+'"><span>'+LV[l]+'</span><i><b style="width:'+Math.round(c[l]/m*100)+'%"></b></i><em>'+ar(c[l])+'</em></div>'; }).join(''):'';
  ['goTrain','goTest','goPaper','qTrain','qTest'].forEach(function(i){ E(i).disabled=!P.length; }); E('quick').classList.toggle('on',!!cur&&!E('setup').hidden); history(); }
function history(){ var H=[]; try{ H=JSON.parse(mem('lxBankHist')||'[]'); }catch(e){} H=H.filter(function(x){ return !S.g||x.g===S.g; }).slice(-5).reverse(); var b=E('hist'); b.hidden=!H.length; if(!H.length) return;
  b.innerHTML='<p class="side-kick">آخر محاولاتي على هذا الجهاز</p><ul class="hs">'+H.map(function(x){ return '<li><span>'+(x.m==='test'?'اختبار':'تدريب')+' · '+qs(x.n)+(S.g?'':' · الصف '+GN[x.g])+'</span><b style="color:'+cat(x.p)[1]+'">'+ar(x.p)+'٪</b></li>'; }).join('')+'</ul>'; }
function screen(id){ ['setup','run','done','paper'].forEach(function(x){ E(x).hidden=x!==id; }); D.body.classList.toggle('in-run',id==='run'); E('quick').classList.toggle('on',id==='setup'&&!!cur); var t=E(id).getBoundingClientRect().top+W.pageYOffset-14; W.scrollTo(0,id==='setup'?Math.min(t,W.pageYOffset):t); }

/* ============ الأسئلة ============ */
var R=null,tick=null;
function begin(mode,items){ var n=items||choose(S.n); if(!n.length) return; R={m:mode,Q:(items?n:mixOrder(n)).map(prep),i:0,t0:Date.now()}; screen('run'); clearInterval(tick); if(mode==='test') tick=setInterval(clock,1000); drawQ(); }
/* من الأسهل إلى الأصعب داخل كل ثلث، حتى لا يبدأ الطالب بأصعب سؤال */
function mixOrder(a){ var o={k:0,a:1,r:2}; mix(a); return a.map(function(q,i){ return [o[q.l]*0.8+i/a.length*1.6+Math.random()*0.4,q]; }).sort(function(x,y){ return x[0]-y[0]; }).map(function(x){ return x[1]; }); }
function clock(){ var e=E('rt'); if(e&&R){ var s=Math.floor((Date.now()-R.t0)/1000); e.textContent=ar(Math.floor(s/60))+':'+ar(('0'+s%60).slice(-2)); } }
function drawQ(){
  hush(); var x=R.Q[R.i],q=x.q,seen=R.m==='train'&&x.pick>=0,h='<div class="rbar"><button type="button" class="ic" data-a="quit" aria-label="إنهاء والعودة إلى الإعداد">'+ICN.x+'</button><div class="rp"><i style="width:'+((R.i+1)/R.Q.length*100)+'%"></i></div><span class="rc">'+ar(R.i+1)+' من '+ar(R.Q.length)+'</span>'+(R.m==='test'?'<span class="rt" id="rt" aria-label="الوقت المنقضي">٠:٠٠</span>':'')+'</div>';
  h+='<article class="qcard"><p class="qmeta"><span class="lv '+q.l+'">'+LV[q.l]+'</span><span class="from">'+esc(q.L.ti)+'</span>'+(voice?'<button type="button" class="ic" data-a="say" aria-label="استمع إلى السؤال">'+ICN.say+'</button>':'')+'</p><h2 class="qtext" id="qt" tabindex="-1">'+q.q+'</h2>'+(q.f?'<div class="qfig">'+q.f+'</div>':'')+'<div class="qopts'+(q.o.length===3&&q.o.every(function(t){ return plain(t).length<=26; })?' o3':'')+'" role="group" aria-labelledby="qt">'+x.ord.map(function(k,j){ var c=''; if(seen){ if(j===x.ok) c=' right'; else if(j===x.pick) c=' wrong'; else c=' dim'; } else if(j===x.pick) c=' sel'; return '<button type="button" class="qopt'+c+'" data-j="'+j+'" aria-pressed="'+(j===x.pick)+'"><b>'+LET[j]+'</b><span>'+q.o[k]+'</span></button>'; }).join('')+'</div>'+(seen?why(x):'')+'</article>';
  h+='<div class="rnav"><button type="button" class="btn line" data-a="prev" '+(R.i?'':'disabled')+'>السابق</button>'+(R.m==='test'?'<div class="dots">'+R.Q.map(function(y,j){ return '<button type="button" data-n="'+j+'" class="'+(j===R.i?'now ':'')+(y.pick>=0?'ans':'')+'" aria-label="السؤال '+ar(j+1)+(y.pick>=0?'، أُجيب عنه':'')+'">'+ar(j+1)+'</button>'; }).join('')+'</div>':'<span></span>')+'<button type="button" class="btn" data-a="next">'+(R.i===R.Q.length-1?(R.m==='test'?'أنهي الاختبار':'أعرض النتيجة'):'التالي')+'</button></div><p class="rwarn" id="rw" role="status"></p>';
  E('run').innerHTML=h; clock(); }
function why(x){ var ok=x.pick===x.ok; return '<div class="qwhy '+(ok?'ok':'no')+'" role="status"><p><b>'+(ok?'إجابة صحيحة.':'الإجابة الصحيحة: '+LET[x.ok]+'.')+'</b> '+(x.q.w||(ok?'':x.q.o[x.q.r]))+'</p></div>'; }
E('run').addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; var a=b.getAttribute('data-a');
  if(b.hasAttribute('data-j')){ answer(+b.getAttribute('data-j')); return; } if(b.hasAttribute('data-n')){ R.i=+b.getAttribute('data-n'); drawQ(); return; }
  if(a==='say') speak(); else if(a==='prev') step(-1); else if(a==='next') step(1); else if(a==='quit'){ var n=R.Q.filter(function(x){ return x.pick>=0; }).length; hush(); clearInterval(tick); if(n>=3&&!R.q){ finish(); } else { R=null; screen('setup'); side(); } } });
function answer(j){ var x=R.Q[R.i]; if(R.m==='train'&&x.pick>=0) return; x.pick=j; var y=W.pageYOffset; drawQ(); W.scrollTo(0,y); var f=E('run').querySelector(R.m==='train'?'.qwhy':'.qopt.sel'); if(f&&R.m==='train'){ var r=f.getBoundingClientRect(),nav=E('run').querySelector('.rnav').getBoundingClientRect().height+16; if(r.bottom>W.innerHeight-nav) W.scrollBy({top:r.bottom-W.innerHeight+nav,behavior:'smooth'}); } var nx=E('run').querySelector('[data-a="next"]'); if(R.m==='train'&&nx) nx.focus({preventScroll:true}); }
function step(d){ var t=R.i+d; if(t<0) return; if(t>=R.Q.length){ var miss=R.Q.map(function(x,i){ return x.pick<0?i:-1; }).filter(function(i){ return i>=0; }); if(R.m==='test'&&miss.length&&!R.warn){ R.warn=true; E('rw').textContent='بقي '+qs(miss.length)+' بلا إجابة: '+miss.map(function(i){ return ar(i+1); }).join('، ')+'. اضغط «أنهي الاختبار» مرة أخرى لإنهائه الآن.'; return; } finish(); return; }
  R.i=t; drawQ(); var top=E('run').getBoundingClientRect().top; if(top<0) W.scrollTo(0,top+W.pageYOffset-14); var h=E('qt'); if(h) h.focus({preventScroll:true}); }
D.addEventListener('keydown',function(e){ if(E('run').hidden||!R||e.ctrlKey||e.altKey||e.metaKey) return; var k=en(e.key); if(/^[1-6]$/.test(k)&&+k<=R.Q[R.i].ord.length){ e.preventDefault(); answer(+k-1); } else if(k==='ArrowLeft'){ e.preventDefault(); step(1); } else if(k==='ArrowRight'){ e.preventDefault(); step(-1); } else if(k==='Enter'&&!(e.target.closest&&e.target.closest('button'))){ e.preventDefault(); step(1); } });

/* ============ النتيجة ============ */
function cat(p){ return p>=80?['متمكّن','#17704B','أحسنت! انتقل إلى دروس جديدة، أو جرّب مستوى الاستدلال وحده.']:p>=50?['قريب من التمكّن','#8A5A0B','راجع الدروس المعلَّمة أدناه، ثم أعد الأسئلة التي أخطأت فيها.']:['يحتاج إلى دعم','#B03427','ابدأ بمراجعة بطاقة كل درس أدناه، ثم أعد التدريب على درس واحد في كل مرة.']; }
function finish(){
  clearInterval(tick); hush(); var A=R.m==='test'?R.Q:R.Q.filter(function(x){ return x.pick>=0; }); if(!A.length){ screen('setup'); return; } R.q=true; var sec=Math.round((Date.now()-R.t0)/1000);
  var ok=0,lv={k:[0,0],a:[0,0],r:[0,0]},LS={},ids=[]; A.forEach(function(x){ var y=x.pick===x.ok?1:0; ok+=y; lv[x.q.l][0]+=y; lv[x.q.l][1]++; var i=x.q.L.id; if(!LS[i]){ LS[i]=[0,0,x.q.L]; ids.push(i); } LS[i][0]+=y; LS[i][1]++; });
  var p=Math.round(ok/A.length*100),c=cat(p),bad=A.filter(function(x){ return x.pick!==x.ok; }),C=2*Math.PI*88;
  try{ var H=JSON.parse(mem('lxBankHist')||'[]'); H.push({d:Date.now(),g:S.g,p:p,n:A.length,m:R.m}); mem('lxBankHist',JSON.stringify(H.slice(-30))); }catch(e){}
  R.sum={ok:ok,n:A.length,p:p,c:c[0],lv:lv}; R.bad=bad.map(function(x){ return x.q; });
  var h='<div class="res-top"><svg viewBox="0 0 220 220" role="img" aria-label="النتيجة '+ar(p)+' في المئة"><circle cx="110" cy="110" r="88" fill="none" stroke="#E3E8E0" stroke-width="20"/><circle cx="110" cy="110" r="88" fill="none" stroke="'+c[1]+'" stroke-width="20" stroke-linecap="'+(p?'round':'butt')+'" stroke-dasharray="'+(C*p/100).toFixed(1)+' '+C.toFixed(1)+'" transform="rotate(-90 110 110)"/><text x="110" y="124" text-anchor="middle" direction="rtl" font-size="46" font-weight="800" fill="'+c[1]+'">'+ar(p)+'٪</text></svg><div><p class="res-kick">'+(R.m==='test'?'نتيجة الاختبار':'نتيجة التدريب')+' · علوم الصف '+GN[S.g]+(R.m==='test'?' · الزمن '+ar(Math.floor(sec/60))+':'+ar(('0'+sec%60).slice(-2)):'')+'</p><h2 id="resH" tabindex="-1" style="color:'+c[1]+'">'+c[0]+'</h2><p>أجبتَ إجابة صحيحة عن <b>'+ar(ok)+' من '+ar(A.length)+'</b>. '+c[2]+'</p><div class="mbs">'+['k','a','r'].map(function(l){ return lv[l][1]?'<div class="mb '+l+'"><span>'+LV[l]+'</span><i><b style="width:'+Math.round(lv[l][0]/lv[l][1]*100)+'%"></b></i><em>'+ar(lv[l][0])+' من '+ar(lv[l][1])+'</em></div>':''; }).join('')+'</div></div></div>';
  h+='<div class="res-btns">'+(bad.length?'<button type="button" class="btn" data-a="wrong">أعيد ما أخطأت فيه ('+ar(bad.length)+')</button>':'')+'<button type="button" class="btn '+(bad.length?'line':'')+'" data-a="again">مجموعة أسئلة جديدة</button><button type="button" class="btn line" data-a="send">أرسل نتيجتي للمعلم</button><button type="button" class="btn line" data-a="setup">أغيّر الدروس</button></div>';
  ids.sort(function(a,b){ return LS[a][0]/LS[a][1]-LS[b][0]/LS[b][1]||a-b; });
  h+='<h3 class="res-h">مستواي في كل درس</h3><ul class="res-ls">'+ids.map(function(i){ var z=LS[i],q=Math.round(z[0]/z[1]*100),t=cat(q); return '<li class="'+(q<80?'need':'')+'"><div><b>'+esc(z[2].ti)+'</b><span style="color:'+t[1]+'">'+ar(z[0])+' من '+ar(z[1])+'</span></div>'+(q<80?'<p>'+z[2].f+'</p>':'')+'<a href="'+ROOT+encodeURI(z[2].h)+'">'+(q<80?'أراجع الدرس':'أفتح الدرس')+'</a></li>'; }).join('')+'</ul>';
  if(bad.length) h+='<h3 class="res-h">أراجع إجاباتي</h3><ol class="res-bad">'+bad.map(function(x){ return '<li><p class="qmeta"><span class="lv '+x.q.l+'">'+LV[x.q.l]+'</span><span class="from">'+esc(x.q.L.ti)+'</span></p><p class="bq">'+x.q.q+'</p>'+(x.q.f?'<div class="qfig">'+x.q.f+'</div>':'')+'<p class="b-no">'+(x.pick<0?'لم أجب عن هذا السؤال':'إجابتي: '+x.q.o[x.ord[x.pick]])+'</p><p class="b-ok">الإجابة الصحيحة: '+x.q.o[x.q.r]+'</p>'+(x.q.w?'<p class="b-w">'+x.q.w+'</p>':'')+'</li>'; }).join('')+'</ol>';
  E('done').innerHTML=h; screen('done'); E('resH').focus({preventScroll:true}); }
E('done').addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; var a=b.getAttribute('data-a');
  if(a==='wrong') begin('train',R.bad); else if(a==='again'){ var not={}; R.Q.forEach(function(x){ not[key(x.q)]=1; }); var n=choose(S.n,not); begin(R.m,n.length>=Math.min(5,S.n)?mixOrder(n):mixOrder(choose(S.n))); } else if(a==='setup'){ screen('setup'); side(); }
  else if(a==='send'){ var s=R.sum,t='بنك أسئلة العلوم — الصف '+GN[S.g]+'\nالنتيجة: '+ar(s.ok)+' من '+ar(s.n)+' ('+ar(s.p)+'٪، '+s.c+')\n'+['k','a','r'].filter(function(l){ return s.lv[l][1]; }).map(function(l){ return LV[l]+': '+ar(s.lv[l][0])+' من '+ar(s.lv[l][1]); }).join('، ')+'\nاسمي: ........'; if(navigator.share&&/Android|iPhone|iPad/i.test(navigator.userAgent)) navigator.share({text:t}).catch(function(){}); else W.open('https://wa.me/?text='+encodeURIComponent(t),'_blank','noopener'); } });

/* ============ الاستماع ============ */
var syn=W.speechSynthesis,voice=null; function getV(){ if(!syn) return; var v=syn.getVoices().filter(function(x){ return /^ar/i.test(x.lang); }); if(!v.length) return; var had=voice; voice=v.filter(function(x){ return /natural|online/i.test(x.name); })[0]||v.filter(function(x){ return /SA/i.test(x.lang); })[0]||v[0]; if(!had&&R&&!E('run').hidden) drawQ(); }
if(syn){ getV(); if(syn.addEventListener) syn.addEventListener('voiceschanged',getV); }
function hush(){ if(syn) syn.cancel(); }
function speak(){ hush(); var x=R.Q[R.i],t=[x.q.q].concat(x.ord.map(function(k,j){ return LET[j]+'. '+x.q.o[k]; })); t.forEach(function(s){ var u=new SpeechSynthesisUtterance(String(s).replace(/<[^>]+>/g,'')); u.voice=voice; u.lang=voice.lang; u.rate=S.g<=3?0.82:0.92; syn.speak(u); }); }

/* ============ ورقة الاختبار ============ */
var PP=null,OPT={ti:'اختبار قصير',sc:'',time:'٣٠ دقيقة',mark:'',models:1,lv:false,spec:true,open:1};
try{ var o0=JSON.parse(mem('lxPaper')||'{}'); for(var kk in o0) OPT[kk]=o0[kk]; }catch(e){}
function newPaper(){ var q=choose(S.n),o={k:0,a:1,r:2}; q.sort(function(a,b){ return o[a.l]-o[b.l]||a.L.id-b.L.id||a.i-b.i; }); PP={Q:q,open:mix(lessons().slice()).slice(0,3)}; }
function letterOrder(q,m){ var a=[],z=[]; q.o.forEach(function(t,k){ (LAST.test(plain(t))?z:a).push(k); }); var s=+q.L.id*31+q.i*7+m*13; for(var i=a.length-1;i>0;i--){ s=(s*1103515245+12345)&0x7fffffff; var j=s%(i+1),t=a[i]; a[i]=a[j]; a[j]=t; } return a.concat(z); }
function orderFor(m){ var a=PP.Q.map(function(_,i){ return i; }); if(!m) return a; var s=m*7919+PP.Q.length; for(var i=a.length-1;i>0;i--){ s=(s*1103515245+12345)&0x7fffffff; var j=s%(i+1),t=a[i]; a[i]=a[j]; a[j]=t; } return a; }
function paperUI(){
  screen('paper'); if(!PP) newPaper();
  E('paper').innerHTML='<div class="p-set noprint"><div class="p-row"><label>عنوان الورقة<input id="oTi" value="'+esc(OPT.ti)+'"></label><label>المدرسة (اختياري)<input id="oSc" value="'+esc(OPT.sc)+'"></label><label>الزمن<input id="oTm" value="'+esc(OPT.time)+'"></label><label>الدرجة الكلية<input id="oMk" inputmode="numeric" value="'+esc(OPT.mark)+'" placeholder="'+ar(PP.Q.length+OPT.open*2)+'"></label><label>عدد النماذج<select id="oMd">'+[1,2,3,4].map(function(n){ return '<option value="'+n+'" '+(+OPT.models===n?'selected':'')+'>'+(n===1?'نموذج واحد':n===2?'نموذجان (أ، ب)':ar(n)+' نماذج')+'</option>'; }).join('')+'</select></label><label>أسئلة مفتوحة<select id="oOp">'+[0,1,2,3].map(function(n){ return '<option value="'+n+'" '+(+OPT.open===n?'selected':'')+'>'+(n?ar(n):'بلا')+'</option>'; }).join('')+'</select></label></div><div class="p-row ck"><label class="check"><input type="checkbox" id="oLv" '+(OPT.lv?'checked':'')+'><span>أُظهر مستوى السؤال للطالب</span></label><label class="check"><input type="checkbox" id="oSp" '+(OPT.spec?'checked':'')+'><span>أضيف جدول المواصفات ومفتاح الإجابة</span></label></div><div class="res-btns"><button type="button" class="btn" data-a="print">طباعة أو حفظ PDF</button><button type="button" class="btn line" data-a="fresh">أسئلة جديدة</button><button type="button" class="btn line" data-a="setup">أغيّر الدروس</button></div><p class="t-note plain">يمكنك استبدال أي سؤال أو حذفه من المعاينة قبل الطباعة.</p></div><div id="sheet" class="sheet"></div>';
  drawSheet(); }
function saveOpt(){ OPT.ti=E('oTi').value; OPT.sc=E('oSc').value; OPT.time=E('oTm').value; OPT.mark=E('oMk').value; OPT.models=+E('oMd').value; OPT.open=+E('oOp').value; OPT.lv=E('oLv').checked; OPT.spec=E('oSp').checked; mem('lxPaper',JSON.stringify(OPT)); E('oMk').placeholder=ar(PP.Q.length+OPT.open*2); }
function terms(){ var t={}; PP.Q.forEach(function(q){ t[q.L.t]=1; }); return t[1]&&t[2]?'':'، الفصل الدراسي '+GN[t[2]?2:1]; }
function hd(m,t2){ var tot=OPT.mark||ar(PP.Q.length+OPT.open*2); return '<header class="s-hd"><div><h1>'+esc(t2||OPT.ti||'اختبار')+(OPT.models>1&&m>=0?' <span class="mdl">نموذج '+LET[m]+'</span>':'')+'</h1><p>العلوم — الصف '+GN[S.g]+' الابتدائي'+terms()+'</p></div><div class="s-in">'+(OPT.sc?'<p>'+esc(OPT.sc)+'</p>':'')+(t2?'':'<p>الزمن: '+esc(ar(OPT.time))+'</p><p>الدرجة: ........ من '+esc(ar(tot))+'</p>')+'</div></header>'; }
function sheetHTML(){
  var h='',n=PP.Q.length,M=+OPT.models||1,op=PP.open.slice(0,OPT.open),keys=[];
  for(var m=0;m<M;m++){ var ord=orderFor(m),K=[];
    h+='<section class="s-pg">'+hd(m)+'<p class="s-nm"><span>الاسم</span><span>الفصل</span><span>التاريخ</span></p><h2>'+(op.length?(S.g<=2?'السُّؤَالُ الْأَوَّلُ: ':'السؤال الأول: '):'')+(S.g<=2?'أَخْتَارُ الْإِجَابَةَ الصَّحِيحَةَ':'أختار الإجابة الصحيحة')+'</h2><ol class="s-q">'+ord.map(function(ix,no){ var q=PP.Q[ix],lo=letterOrder(q,m); K.push([LET[lo.indexOf(q.r)],q]); var long=Math.max.apply(null,q.o.map(function(t){ return plain(t).length; }));
      return '<li><div class="qq"><span class="no">'+ar(no+1)+'</span><div class="tx">'+q.q+(OPT.lv?' <span class="lvp">'+LV[q.l]+'</span>':'')+'</div>'+(m===0?'<span class="edit noprint"><button type="button" data-swap="'+ix+'">استبدال</button><button type="button" data-del="'+ix+'" aria-label="حذف السؤال '+ar(no+1)+'">حذف</button></span>':'')+'</div>'+(q.f?'<div class="qfig">'+q.f+'</div>':'')+'<div class="op '+(long>34?'c1':long>15||q.o.length<4?'c2':'c4')+(q.o.length===3&&long<=22?' c3':'')+'">'+lo.map(function(k,j){ return '<span><b>'+LET[j]+'</b>'+q.o[k]+'</span>'; }).join('')+'</div></li>'; }).join('')+'</ol>'; keys.push(K);
    if(op.length) h+='<h2>'+(S.g<=2?'السُّؤَالُ الثَّانِي: أُفَكِّرُ وَأُفَسِّرُ':'السؤال الثاني: أفكّر وأفسّر')+'</h2><ol class="s-q">'+op.map(function(x,i){ return '<li class="opn"><div class="qq"><span class="no">'+LET[i]+'</span><div class="tx">'+x.x[0]+' <span class="lvp">(درجتان)</span></div></div><i></i><i></i><i></i></li>'; }).join('')+'</ol>';
    h+='<p class="s-ft">'+(S.g<=2?'أُرَاجِعُ إِجَابَاتِي قَبْلَ أَنْ أُسَلِّمَ الْوَرَقَةَ.':'أراجع إجاباتي قبل أن أسلّم الورقة.')+'</p></section>'; }
  if(OPT.spec){ h+='<section class="s-pg key">'+hd(-1,'مفتاح الإجابة وجدول المواصفات')+keys.map(function(K,m){ var rows=''; for(var a=0;a<K.length;a+=10){ var z=K.slice(a,a+10); rows+='<tr><th>السؤال</th>'+z.map(function(_,i){ return '<td>'+ar(a+i+1)+'</td>'; }).join('')+'</tr><tr class="an"><th>الإجابة</th>'+z.map(function(x){ return '<td>'+x[0]+'</td>'; }).join('')+'</tr>'; } return '<h2>'+(M>1?'مفتاح نموذج '+LET[m]:'مفتاح الإجابة')+'</h2><table class="kt">'+rows+'</table>'; }).join('');
    var T={},ids=[]; PP.Q.forEach(function(q){ if(!T[q.L.id]){ T[q.L.id]={k:0,a:0,r:0,L:q.L}; ids.push(q.L.id); } T[q.L.id][q.l]++; }); ids.sort(); var su={k:0,a:0,r:0}; ids.forEach(function(i){ ['k','a','r'].forEach(function(l){ su[l]+=T[i][l]; }); });
    h+='<h2>جدول المواصفات</h2><table class="sp"><tr><th>الدرس</th><th>معرفة</th><th>تطبيق</th><th>استدلال</th><th>المجموع</th><th>الوزن</th></tr>'+ids.map(function(i){ var x=T[i],s=x.k+x.a+x.r; return '<tr><td>'+esc(plain(x.L.ti))+'</td>'+['k','a','r'].map(function(l){ return '<td>'+(x[l]?ar(x[l]):'—')+'</td>'; }).join('')+'<td>'+ar(s)+'</td><td>'+ar(Math.round(s/n*100))+'٪</td></tr>'; }).join('')+'<tr class="tot"><td>المجموع</td><td>'+ar(su.k)+'</td><td>'+ar(su.a)+'</td><td>'+ar(su.r)+'</td><td>'+ar(n)+'</td><td>١٠٠٪</td></tr><tr class="tot"><td>الوزن</td><td>'+ar(Math.round(su.k/n*100))+'٪</td><td>'+ar(Math.round(su.a/n*100))+'٪</td><td>'+ar(Math.round(su.r/n*100))+'٪</td><td colspan="2"></td></tr></table>';
    if(op.length) h+='<h2>إجابات مقترحة للأسئلة المفتوحة</h2><ol class="ks">'+op.map(function(x){ return '<li>'+x.x[1]+'</li>'; }).join('')+'</ol><p class="t-note plain">درجتان للإجابة الصحيحة مع التفسير، ودرجة واحدة للإجابة الصحيحة بلا تفسير أو بتفسير ناقص.</p>';
    var W1=keys[0].map(function(x,i){ return [i+1,x[1]]; }).filter(function(x){ return x[1].w; }); if(W1.length) h+='<h2>تفسير الإجابات'+(M>1?' (بأرقام نموذج أ)':'')+'</h2><ul class="kw">'+W1.map(function(x){ return '<li><b>'+ar(x[0])+'.</b> '+x[1].w+'</li>'; }).join('')+'</ul>'; h+='</section>'; }
  return h; }
function drawSheet(){ E('sheet').innerHTML=sheetHTML(); }
E('paper').addEventListener('input',function(e){ if(e.target.closest('.p-set')){ saveOpt(); drawSheet(); } });
E('paper').addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; var a=b.getAttribute('data-a');
  if(b.hasAttribute('data-del')){ if(PP.Q.length>1) PP.Q.splice(+b.getAttribute('data-del'),1); saveOpt(); drawSheet(); return; }
  if(b.hasAttribute('data-swap')){ var i=+b.getAttribute('data-swap'),q=PP.Q[i],not={}; PP.Q.forEach(function(x){ not[key(x)]=1; }); q.seen=1; var P=pool().filter(function(x){ return !not[key(x)]; }),c=P.filter(function(x){ return x.l===q.l&&x.L.id===q.L.id; }); if(!c.length) c=P.filter(function(x){ return x.l===q.l; }); if(!c.length) c=P; if(c.length) PP.Q[i]=c[Math.floor(Math.random()*c.length)]; else b.textContent='لا بديل'; if(c.length) drawSheet(); return; }
  if(a==='print'){ var t=D.title; D.title=(OPT.ti||'اختبار')+' - علوم الصف '+GN[S.g]; W.print(); setTimeout(function(){ D.title=t; },800); } else if(a==='fresh'){ newPaper(); drawSheet(); } else if(a==='setup'){ screen('setup'); side(); } });

/* ============ البدء ============ */
E('goTrain').onclick=E('qTrain').onclick=function(){ begin('train'); }; E('goTest').onclick=E('qTest').onclick=function(){ begin('test'); }; E('goPaper').onclick=function(){ PP=null; newPaper(); paperUI(); };
(function(){ var u=new URLSearchParams(location.search),id=en(u.get('upto')||''),l=en(u.get('l')||'').split(',').filter(function(x){ return /^[1-6][12]\d\d$/.test(x); }),g=+en(u.get('g')||0),t=+en(u.get('t')||0),m=u.get('m'),n=+en(u.get('n')||0),then=function(){ side(); if(m==='train'||m==='test') begin(m); else if(m==='paper') E('goPaper').click(); };
  if([5,10,15,20,30].indexOf(n)>=0) S.n=n;
  if(/^[1-6][12]\d\d$/.test(id)){ g=+id[0]; S.t=+id[1]; S.upto=id; load(g,function(d){ setGrade(g,d.L.filter(function(x){ return x.t===S.t&&x.id<=id; }).map(function(x){ return x.id; }),then); }); return; }
  if(l.length){ g=+l[0][0]; S.t=l.every(function(x){ return x[1]===l[0][1]; })?+l[0][1]:0; if(l.length>=4&&!n) S.n=15; setGrade(g,l,then); return; }
  if(g>=1&&g<=6){ S.t=t===1||t===2?t:0; setGrade(g,null,then); return; }
  var last=+mem('lxBankG')||0; drawTop(); side(); if(last) setGrade(last); })();
W.LXBank={S:S,choose:choose,begin:begin,get R(){ return R; },get PP(){ return PP; }};
})();

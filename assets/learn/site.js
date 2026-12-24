/* بوابة العلوم — الصفحة الرئيسة وصفحات الصفوف: البحث، والتقدّم، والحفظ بلا إنترنت. إعداد: نايف المطيري */
(function(){"use strict";
var D=document,W=window,E=function(i){ return D.getElementById(i); },ROOT=D.body.getAttribute('data-root')||'',GN=['','الأول','الثاني','الثالث','الرابع','الخامس','السادس'];
function ar(n){ return String(n).replace(/\d/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; }); }
function en(s){ return String(s||'').replace(/[٠-٩]/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'.indexOf(d); }); }
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function mem(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
function norm(s){ return en(s).replace(/[\u064B-\u0652\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/[^\u0621-\u064A0-9 ]/g,' ').replace(/\s+/g,' ').trim(); }
var LIST=null; var wait=null; function list(cb){ if(LIST){ cb(LIST); return; } if(wait){ wait.push(cb); return; } wait=[cb]; var s=D.createElement('script'); s.src=ROOT+'assets/learn/lessons.js?v=6'; s.onerror=function(){ wait=null; s.remove(); }; s.onload=function(){ LIST=W.LXL.map(function(x){ return {id:x[0],ti:x[1],g:x[2],t:x[3],u:x[4],h:x[5],k:norm(x[1]),ku:norm(x[4]),kw:' '+(x[6]||'')}; }); var c=wait; wait=null; c.forEach(function(f){ f(LIST); }); }; D.head.appendChild(s); }

/* ============ البحث في الدروس ============ */
var q=E('q'),hits=E('hits'),sel=-1;
if(q){
  var ORD=[['اول','1'],['ثاني','2'],['ثالث','3'],['رابع','4'],['خامس','5'],['سادس','6']];
  var find=function(v){ var n=norm(v); if(!n) return []; if(/^\d+$/.test(n)) return LIST.filter(function(x){ return x.id.indexOf(n)===0; }).slice(0,14);
    var g=0; n=n.replace(/(?:^| )(?:الصف |صف )?(?:ال)?(اول|ثاني|ثالث|رابع|خامس|سادس)(?= |$)/,function(m,a){ ORD.forEach(function(o){ if(o[0]===a) g=+o[1]; }); return ' '; }).replace(/(^| )(علوم|درس|الصف|صف|ابتدائي|الابتدائي)(?= |$)/g,' ').trim(); var w=n.split(' ').filter(Boolean).map(function(z){ return z.replace(/^ال(?=..)/,''); });
    return LIST.map(function(x){ if(g&&x.g!==g) return null; var sc=0; for(var i=0;i<w.length;i++){ var a=x.k.indexOf(w[i]),b=x.ku.indexOf(w[i]),c=x.kw.indexOf(' '+w[i]); if(a<0&&b<0&&c<0) return null; sc+=a>=0?(a<=2||x.k.charAt(a-1)===' '||/(^| )ال$/.test(x.k.slice(0,a))?0:2):c>=0?1:5; } return [sc,x]; }).filter(Boolean).sort(function(a,b){ return a[0]-b[0]||(a[1].id<b[1].id?-1:1); }).map(function(z){ return z[1]; }).slice(0,14); };
  var draw=function(){ var v=q.value.trim(); if(!v||!LIST){ hits.hidden=true; q.setAttribute('aria-expanded','false'); return; } var r=find(v); sel=-1; hits.innerHTML=r.length?r.map(function(x,i){ return '<li role="option" id="h'+i+'" aria-selected="false"><a href="'+esc(encodeURI(x.h))+'" tabindex="-1"><b>'+esc(x.ti)+'</b><small>الصف '+GN[x.g]+' · الفصل '+GN[x.t]+' · '+esc(x.u)+'</small><i>'+ar(x.id)+'</i></a></li>'; }).join(''):'<li class="none">لم نجد درسًا بهذه الكلمة. جرّب كلمة أقصر، أو اكتب رقم الدرس.</li>'; hits.hidden=false; q.setAttribute('aria-expanded','true'); };
  q.addEventListener('focus',function(){ list(draw); }); q.addEventListener('input',function(){ list(draw); });
  q.addEventListener('keydown',function(e){ var o=[].slice.call(hits.querySelectorAll('[role="option"]')); if(e.key==='Escape'){ hits.hidden=true; return; } if(e.key==='Enter'){ var a=(o[sel]||o[0]); if(a) location.href=a.querySelector('a').href; return; } if(e.key!=='ArrowDown'&&e.key!=='ArrowUp'||!o.length) return; e.preventDefault(); sel=(sel+(e.key==='ArrowDown'?1:-1)+o.length)%o.length; o.forEach(function(x,i){ x.setAttribute('aria-selected',i===sel?'true':'false'); }); q.setAttribute('aria-activedescendant','h'+sel); o[sel].scrollIntoView({block:'nearest'}); });
  D.addEventListener('click',function(e){ if(!e.target.closest('#find')) hits.hidden=true; });
}
/* متابعة آخر درس فُتح على هذا الجهاز */
var rs=E('resume'),last=mem('lxLast'); if(rs&&last) list(function(L){ var x=L.filter(function(z){ return z.id===last; })[0],p=null; try{ p=JSON.parse(mem('lxPos:'+last)); }catch(e){} if(!x||!p||Date.now()-p[1]>14*864e5) return; rs.innerHTML='آخر درس: <a href="'+esc(encodeURI(x.h))+'#'+(p[0]+1)+'">'+esc(x.ti)+'</a> <span>الصف '+GN[x.g]+'، الشريحة '+ar(p[0]+1)+'</span>'; rs.hidden=false; });

/* ============ تقدّم الطالب على بطاقات الدروس ============ */
[].forEach.call(D.querySelectorAll('.lesson-link[data-id]'),function(a){ var r=null; try{ r=JSON.parse(mem('lxRes:'+a.getAttribute('data-id'))); }catch(e){} if(!r) return; var c=r.p>=80?['ok','متمكّن']:r.p>=50?['mid','قريب من التمكّن']:['low','يحتاج إلى دعم'],b=D.createElement('span'); b.className='badge '+c[0]; b.innerHTML='<b>'+ar(r.p)+'٪</b> '+c[1]; a.insertBefore(b,a.querySelector('.lesson-arrow')); });

/* ============ التثبيت والعمل بلا إنترنت ============ */
var WEB=/^http/.test(location.protocol)&&W.isSecureContext;
if('serviceWorker' in navigator&&WEB) W.addEventListener('load',function(){ navigator.serviceWorker.register(ROOT+'sw.js',{scope:ROOT||'./'}).catch(function(){}); });
var ip=null; W.addEventListener('beforeinstallprompt',function(e){ e.preventDefault(); ip=e; var c=E('install'),b=E('installBtn'); if(c) c.querySelector('.card-cta').firstChild.nodeValue='ثبّت البوابة الآن '; if(b) b.hidden=false; });
[E('install'),E('installBtn')].forEach(function(b){ if(b) b.addEventListener('click',function(e){ if(!ip) return; e.preventDefault(); ip.prompt(); ip=null; if(b.id==='installBtn') b.hidden=true; }); });
var sv=E('saveGrade'); if(sv){ var m=E('saveMsg'),busy=false;
  if(mem('lxSaved:'+D.body.getAttribute('data-g')+D.body.getAttribute('data-t'))) m.textContent='محفوظة على هذا الجهاز. اضغط للتحديث';
  sv.addEventListener('click',function(){ if(busy) return; if(!W.caches||!WEB){ m.textContent='هذا المتصفح لا يدعم الحفظ'; return; } busy=true;
    var L=[].map.call(D.querySelectorAll('.lesson-link[data-id]'),function(a){ return a.href; }),abs=function(x,b){ return new URL(x,b||location.href).href; },done=0,fail=0,seen={};
    caches.open('sp-saved').then(function(C){
      function put(url){ if(seen[url]||url.indexOf(location.origin)!==0) return Promise.resolve(null); seen[url]=1; return fetch(url,{cache:'no-cache'}).then(function(r){ if(!r.ok) throw 0; return C.put(url,r.clone()).then(function(){ return r; }); }).catch(function(){ fail++; return null; }); }
      function one(url){ return put(url).then(function(r){ return r?r.text():''; }).then(function(tx){ var R=[],x=/(?:src|href)="([^"#]+\.(?:css|js|jpe?g|png|webp|svg)(?:\?[^"]*)?)"/g,k; while((k=x.exec(tx))) R.push(put(abs(k[1].replace(/&amp;/g,'&'),url))); return Promise.all(R); }).then(function(){ done++; m.textContent='حُفظ '+ar(done)+' من '+ar(L.length)+'…'; }); }
      var i=0; function lane(){ return i<L.length?one(L[i++]).then(lane):Promise.resolve(); }
      m.textContent='يبدأ الحفظ…';
      Promise.all([put(location.href.split(/[?#]/)[0]),put(abs(ROOT+'index.html')),put(abs(ROOT+'bank/index.html')),put(abs(ROOT+'bank/data/g'+D.body.getAttribute('data-g')+'.js?v=6')),put(abs(ROOT+'assets/learn/fonts/naskh-arabic.woff2')),put(abs(ROOT+'assets/learn/fonts/naskh-latin.woff2')),put(abs(ROOT+'assets/cairo-arabic.woff2')),put(abs(ROOT+'assets/cairo-latin.woff2')),put(abs(ROOT+'assets/portal.css?v=6')),put(abs(ROOT+'assets/learn/site.css?v=6')),put(abs(ROOT+'assets/learn/site.js?v=6')),put(abs(ROOT+'assets/learn/bank.js?v=6'))]).then(function(){ return Promise.all([lane(),lane(),lane()]); }).then(function(){ busy=false; m.textContent=fail?'حُفظت الدروس، وتعذّر حفظ '+ar(fail)+' من الملفات. أعد المحاولة':'اكتمل الحفظ. تعمل الدروس الآن بلا إنترنت'; try{ if(!fail) localStorage.setItem('lxSaved:'+D.body.getAttribute('data-g')+D.body.getAttribute('data-t'),'1'); if(navigator.storage&&navigator.storage.persist) navigator.storage.persist(); }catch(e){} });
    }).catch(function(){ busy=false; m.textContent='تعذّر الحفظ. تحقق من المساحة المتاحة'; }); }); }
})();

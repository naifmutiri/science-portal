/* ==========================================================
   أدوات العرض الصفّي — الإصدار ٣
   ١) وضع العرض البعيد: تكبير نصوص الشريحة بقدر ما تتسع (بأربع درجات قابلة للضبط)
      • القياس على النص نفسه لا على إطار الشريحة، وما زاد عن الشاشة يُمرَّر ولا يختفي.
   ٢) العدسة:
      • الضغط على نص  ← «قارئ الفقرة»: تُعرض الفقرة كاملة مكبّرة وتُعاد صياغة
        أسطرها لتملأ الشاشة، فلا ينقطع السطر أبدًا، مع التنقل بين الفقرات.
      • الضغط على صورة/رسم ← «تكبير الموضع» مع السحب للتحريك، والأسهم،
        والعجلة، ودرجات التكبير، وخريطة مصغّرة تبيّن موضعك.
   إعداد: نايف المطيري
   ========================================================== */
(function(){"use strict";
try{
  var stage=document.getElementById('stage'), vp=document.getElementById('viewport'),
      bar=document.getElementById('bar');
  if(!stage||!vp||!bar||window.__pv2) return;
  var root=document.documentElement;
  function reading(){ return root.classList.contains('lx-read'); }
  window.__pv2=true;
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  if(!slides.length) return;

  function $(t,c,txt){ var e=document.createElement(t); if(c) e.className=c; if(txt!=null) e.textContent=txt; return e; }
  function clamp(v,a,b){ return Math.min(b,Math.max(a,v)); }
  function active(){ return document.querySelector('.slide.on'); }
  function ls(k,v){ try{ if(v===undefined) return localStorage.getItem(k); localStorage.setItem(k,v); }catch(e){ return null; } }
  function ar(n){ return String(n).replace(/\d/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[d];}); }

  /* ============ الرسائل القصيرة ============ */
  var tip=$('div'); tip.id='pv-tip'; tip.setAttribute('role','status'); document.body.appendChild(tip);
  var tipT=null;
  function say(t,ms){ tip.textContent=t; tip.classList.add('on');
    clearTimeout(tipT); tipT=setTimeout(function(){tip.classList.remove('on');},ms||2400); }

  /* ======================================================
     التحويل الهندسي للمسرح (ملاءمة الشاشة + التكبير)
     ====================================================== */
  var mode='off';            /* off | arm | zoom | read */
  var lens=2, cx=.5, cy=.5;  /* مركز العدسة: كسور من المسرح */
  var G={S:1,tx:0,ty:0,ox:0,oy:0,lw:1600,lh:900,vw:1,vh:1,S0:1};
  var lastT='';
  function geom(){
    G.lw=stage.offsetWidth||1600; G.lh=stage.offsetHeight||900;
    G.vw=vp.clientWidth||window.innerWidth; G.vh=vp.clientHeight||window.innerHeight;
    G.ox=stage.offsetLeft; G.oy=stage.offsetTop;   /* موضع التخطيط لا يتأثر بالتحويل */
    G.S0=Math.min(G.vw/G.lw, G.vh/G.lh);
  }
  function apply(anim){
    if(reading()){ if(stage.style.transform){ stage.style.transform=''; } lastT=''; return; }
    geom();
    var z=(mode==='zoom')?lens:1, S=G.S0*z, W=G.lw*S, H=G.lh*S, tx, ty;
    if(z>1){
      tx=G.vw/2-G.ox-cx*W; ty=G.vh/2-G.oy-cy*H;
      if(W<=G.vw) tx=(G.vw-W)/2-G.ox; else tx=clamp(tx, G.vw-G.ox-W, -G.ox);
      if(H<=G.vh) ty=(G.vh-H)/2-G.oy; else ty=clamp(ty, G.vh-G.oy-H, -G.oy);
      /* حدّث المركز بعد القصّ حتى لا يتراكم السحب خارج الحدود */
      cx=(G.vw/2-G.ox-tx)/W; cy=(G.vh/2-G.oy-ty)/H;
    } else {
      tx=(G.vw-W)/2-G.ox; ty=(G.vh-H)/2-G.oy;
    }
    G.S=S; G.tx=tx; G.ty=ty;
    stage.classList.toggle('pv-anim', !!anim);
    stage.style.transformOrigin='0 0';
    stage.style.transform='translate('+tx.toFixed(2)+'px,'+ty.toFixed(2)+'px) scale('+S.toFixed(5)+')';
    lastT=stage.style.transform;
    if(mode==='zoom') drawMap();
  }
  /* بعض الدروس تعيد ضبط التحويل عند ملء الشاشة؛ نستعيد تحويلنا فورًا */
  new MutationObserver(function(){
    if(reading()) return;
    if(stage.style.transform!==lastT || stage.style.transformOrigin.indexOf('0')!==0) apply(false);
  }).observe(stage,{attributes:true,attributeFilter:['style']});
  function later(){ apply(false); setTimeout(function(){apply(false);},160); setTimeout(function(){apply(false);},420); }
  window.addEventListener('resize', later);
  window.addEventListener('orientationchange', later);
  document.addEventListener('fullscreenchange', later);
  document.addEventListener('webkitfullscreenchange', later);

  /* موضع عنصر بوحدات المسرح */
  function srect(el){
    var r=stage.getBoundingClientRect(), b=el.getBoundingClientRect(), s=(r.width/G.lw)||1;
    return {x:(b.left-r.left)/s, y:(b.top-r.top)/s, w:b.width/s, h:b.height/s};
  }

  /* ======================================================
     وضع العرض البعيد
     ====================================================== */
  var LEVELS=[1.15,1.30,1.45,1.60], CEIL=40, far=false;
  var fl=parseInt(ls('pvFarL')||'1',10); if(!(fl>=0&&fl<LEVELS.length)) fl=1;
  function baseSize(el){
    if(el.getAttribute('data-pvb')===null)
      el.setAttribute('data-pvb', String(parseFloat(getComputedStyle(el).fontSize)||0));
    return parseFloat(el.getAttribute('data-pvb'));
  }
  function baseLH(el){
    if(el.getAttribute('data-pvl')===null){
      var v=getComputedStyle(el).lineHeight;
      el.setAttribute('data-pvl', (v==='normal')?'0':String(parseFloat(v)||0));
    }
    return parseFloat(el.getAttribute('data-pvl'));
  }
  function setF(sl,f){
    var n=sl.querySelectorAll('*');
    for(var i=0;i<n.length;i++){
      var el=n[i], b=baseSize(el), l=baseLH(el);
      if(b && b<CEIL){
        el.style.fontSize=(b*f).toFixed(2)+'px';
        if(l) el.style.lineHeight=(l*f*0.94).toFixed(2)+'px';
      } else { el.style.fontSize=''; el.style.lineHeight=''; }
    }
  }
  function clearF(sl){
    var n=sl.querySelectorAll('[data-pvb]');
    for(var i=0;i<n.length;i++){ n[i].style.fontSize=''; n[i].style.lineHeight=''; }
  }
  /* هل يتسع محتوى الشريحة كاملًا؟ المتن حاوية قابلة للتمرير، فارتفاع محتواها قياس صادق للنص */
  function bodyOf(sl){ var k=sl.children; for(var i=0;i<k.length;i++) if(k[i].classList.contains('body')) return k[i]; return null; }
  function fits(sl){
    var b=bodyOf(sl);
    if(b) return b.scrollHeight<=b.clientHeight+3 && b.scrollWidth<=b.clientWidth+3 && b.clientHeight>120;
    var r=sl.getBoundingClientRect(), sc=(r.width/(sl.offsetWidth||1600))||1, k=sl.children, tol=2*sc;
    for(var i=0;i<k.length;i++){
      if(getComputedStyle(k[i]).display==='none') continue;
      var q=k[i].getBoundingClientRect(); if(!q.width&&!q.height) continue;
      if(q.top<r.top-tol||q.bottom>r.bottom-72*sc||q.left<r.left-tol||q.right>r.right+tol) return false;
      if(k[i].scrollHeight>k[i].clientHeight+3 && getComputedStyle(k[i]).overflowY!=='visible') return false;
    }
    return true;
  }
  /* إن ضاق المكان: نضمّ الفراغات أولًا، ثم تصغير طفيف لا يتجاوز ١٤٪، وما زاد يُمرَّر داخل الشريحة ولا يختفي.
     البعيد: أكبر درجة تتسع، ولا تقلّ عن ١٫١٥. */
  var FARMIN=1.15;
  function snug(sl,on){
    if(sl.classList.contains('pv-snug')===!!on) return; clearF(sl); sl.classList.toggle('pv-snug',!!on);
    var n=sl.querySelectorAll('ul.list[style*="font-size"] li,ul.list[style*="font-size"] li *');
    for(var i=0;i<n.length;i++){ n[i].removeAttribute('data-pvb'); n[i].removeAttribute('data-pvl'); }
  }
  function tune(sl){
    if(!sl||reading()||!sl.classList.contains('on')) return;
    var f=1, g, pass; snug(sl,false); clearF(sl);
    if(!far){
      if(!fits(sl)){
        snug(sl,true);
        if(!fits(sl)){
          for(g=0.95; g>0.855; g-=0.045){ setF(sl,g); if(fits(sl)){ f=g; break; } }
          if(f===1) clearF(sl);
        }
      }
    } else {
      for(pass=0; pass<2; pass++){
        if(pass) snug(sl,true);
        f=LEVELS[fl];
        while(f>FARMIN+0.001){ setF(sl,f); if(fits(sl)) break; f-=0.05; }
        if(f<=FARMIN+0.001){ f=Math.min(FARMIN,LEVELS[fl]); setF(sl,f); }
        if(fits(sl)) break;
      }
    }
    sl.setAttribute('data-pvf', f.toFixed(2));
    document.dispatchEvent(new CustomEvent('pv:tuned',{detail:{slide:sl,f:f}}));
    return f;
  }
  function retuneAll(){ for(var i=0;i<slides.length;i++){ slides[i].removeAttribute('data-pvf'); snug(slides[i],false); clearF(slides[i]); } }
  function farMsg(f){
    var lvl=['خفيف','متوسط','كبير','أقصى'][fl];
    var b=active()&&bodyOf(active()), more=b&&b.scrollHeight>b.clientHeight+3;
    say('العرض البعيد: '+lvl+(f&&f<LEVELS[fl]-0.01?' — كُبِّر النص ×'+ar(f.toFixed(2))+(more?' ومرّر لرؤية الباقي':' بقدر ما تتسع الشريحة'):''));
  }
  function setFar(on,quiet){
    far=!!on;
    stage.classList.toggle('pv-far', far);
    bFar.classList.toggle('pv-on', far);
    bFar.setAttribute('aria-pressed', far?'true':'false');
    bar.classList.toggle('pv-far-open', far); fitBar();
    retuneAll();
    var f=tune(active());
    ls('pvFar', far?'1':'0');
    if(!quiet){ if(far) farMsg(f); else say('العرض البعيد: متوقف'); }
  }
  function farStep(d){
    var n=clamp(fl+d,0,LEVELS.length-1); if(n===fl){ say(d>0?'هذا أكبر مستوى':'هذا أصغر مستوى'); return; }
    fl=n; ls('pvFarL',String(fl)); retuneAll(); farMsg(tune(active()));
  }

  /* ======================================================
     اختيار الفقرة المقصودة من موضع الضغط
     ====================================================== */
  var BLOCKISH=/^(block|flex|grid|list-item|table|table-row|table-cell|flow-root|inline-block|inline-flex|inline-grid)$/;
  function txtLen(el){ return (el.textContent||'').replace(/\s+/g,'').length; }
  function isMediaEl(el){ return /^(IMG|SVG|CANVAS|VIDEO|PICTURE)$/i.test(el.tagName); }
  function slideOf(el){ return el && el.closest ? el.closest('.slide') : null; }
  function chooseBlock(t){
    if(!t) return null;
    if(t.nodeType===3) t=t.parentElement;
    var sl=slideOf(t); if(!sl || t===sl) return null;
    var el=t, svgTop=t.closest('svg');
    if(svgTop){ el=svgTop; }
    while(el && el!==sl && !isMediaEl(el) && !BLOCKISH.test(getComputedStyle(el).display)) el=el.parentElement;
    if(!el || el===sl) return null;
    var sr=srect(sl);
    if(/^T[DH]$/.test(el.tagName) && el.parentElement) el=el.parentElement;      /* صف الجدول كاملًا */
    while(txtLen(el)<16 && !isMediaEl(el) && !/^(LI|P|H1|H2|H3|H4|H5|TR|BLOCKQUOTE)$/.test(el.tagName)){
      var er=srect(el);
      if(er.w>sr.w*0.45 && !/^inline/.test(getComputedStyle(el).display)) break;   /* سطر عريض قائم بذاته */
      var p=el.parentElement; if(!p||p===sl) break;
      var pr=srect(p);
      if(pr.h>sr.h*0.62 || (pr.w>sr.w*0.97 && pr.h>sr.h*0.35)) break;
      el=p;
    }
    var r=srect(el);
    if(r.h>sr.h*0.86 && r.w>sr.w*0.9) return null;
    if(!r.w||!r.h) return null;
    return el;
  }
  function isMediaBlock(el){
    if(!el) return false;
    if(isMediaEl(el)) return true;
    return !!el.querySelector('img,svg,canvas,video') && txtLen(el)<40;
  }
  /* قائمة فقرات الشريحة للتنقل بينها */
  function blocksOf(sl){
    var out=[], w=document.createTreeWalker(sl, NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT, null), n;
    while((n=w.nextNode())){
      var cand=null;
      if(n.nodeType===3){ if(n.nodeValue.replace(/\s+/g,'').length) cand=n.parentElement; }
      else if(isMediaEl(n) && !(n.parentElement && n.parentElement.closest('svg'))) cand=n;
      if(!cand) continue;
      var r=cand.getBoundingClientRect(); if(!r.width||!r.height) continue;
      var b=chooseBlock(cand); if(!b) continue;
      if(out.indexOf(b)<0) out.push(b);
    }
    /* أبقِ الأوسع إذا احتوى أحدهما الآخر */
    return out.filter(function(a){ return !out.some(function(b){ return b!==a && b.contains(a); }); });
  }

  /* ======================================================
     اللوحة العائمة
     ====================================================== */
  var panel=$('div'); panel.id='pv-panel'; panel.setAttribute('role','toolbar'); panel.setAttribute('aria-label','أدوات العدسة');
  document.body.appendChild(panel);
  function pbtn(label,fn,cls,title){
    var b=$('button',cls||'',label); b.type='button'; if(title){ b.title=title; b.setAttribute('aria-label',title); }
    b.addEventListener('click',function(e){ e.stopPropagation(); fn(); }); return b;
  }
  var map=$('div'); map.id='pv-map'; map.title='اضغط للانتقال إلى موضع في الشريحة';
  var mapR=$('i'); map.appendChild(mapR);
  map.addEventListener('click',function(e){
    e.stopPropagation(); var r=map.getBoundingClientRect();
    cx=clamp((e.clientX-r.left)/r.width,0,1); cy=clamp((e.clientY-r.top)/r.height,0,1); apply(true);
  });
  function drawMap(){
    var W=G.lw*G.S, H=G.lh*G.S, x0=G.ox+G.tx, y0=G.oy+G.ty;
    var l=clamp(-x0/W,0,1), t=clamp(-y0/H,0,1), w=clamp(G.vw/W,0,1), h=clamp(G.vh/H,0,1);
    mapR.style.left=(l*100)+'%'; mapR.style.top=(t*100)+'%';
    mapR.style.width=(Math.min(w,1-l)*100)+'%'; mapR.style.height=(Math.min(h,1-t)*100)+'%';
    if(lvlEl) lvlEl.textContent='×'+ar(lens.toFixed(lens%1?1:0));
  }
  var lvlEl=null;
  function sep(){ return $('span','pv-sep'); }
  function buildPanel(){
    panel.innerHTML=''; lvlEl=null;
    if(mode==='off'){ panel.classList.remove('on'); return; }
    panel.appendChild(pbtn('✕ إغلاق',closeLens,'pv-close','إغلاق العدسة (Esc)'));
    if(mode==='arm'){
      panel.appendChild($('span','pv-hint','اضغط على السطر أو الفقرة لقراءتها مكبّرة، أو على الصورة لتكبيرها'));
    } else if(mode==='zoom'){
      panel.appendChild(sep());
      panel.appendChild(pbtn('−',function(){ zoomBy(-0.5); },'','تصغير (-)'));
      lvlEl=$('span','pv-lvl'); panel.appendChild(lvlEl);
      panel.appendChild(pbtn('+',function(){ zoomBy(0.5); },'','تكبير (+)'));
      panel.appendChild(sep());
      panel.appendChild(map);
      panel.appendChild(pbtn('📖 قراءة فقرة',function(){ setMode('arm'); say('اضغط على الفقرة المراد قراءتها'); },'','اختر فقرة لعرضها في القارئ'));
      panel.appendChild($('span','pv-hint','اسحب للتحريك · الأسهم · العجلة'));
    } else if(mode==='read'){
      panel.appendChild(sep());
      var bp=pbtn('▶ السابقة',function(){ readStep(-1); },'','الفقرة السابقة (→)');
      var bn=pbtn('التالية ◀',function(){ readStep(1); },'','الفقرة التالية (←)');
      bp.disabled=(rIdx<=0); bn.disabled=(rIdx>=rList.length-1);
      panel.appendChild(bp); panel.appendChild(bn);
      panel.appendChild(sep());
      panel.appendChild(pbtn('أ−',function(){ readScale(-1); },'','تصغير الخط'));
      panel.appendChild(pbtn('أ+',function(){ readScale(1); },'','تكبير الخط'));
      panel.appendChild(sep());
      panel.appendChild(pbtn('🔍 تكبير الموضع',function(){ var b=rList[rIdx]; closeReader(); zoomToBlock(b); },'','عرض الموضع نفسه داخل الشريحة'));
      if(rList.length>1) panel.appendChild($('span','pv-hint',ar(rIdx+1)+' من '+ar(rList.length)));
    }
    panel.classList.add('on');
    if(mode==='zoom') drawMap();
  }

  /* ======================================================
     إدارة الأوضاع
     ====================================================== */
  var hoverEl=null;
  function unhover(){ if(hoverEl){ hoverEl.classList.remove('pv-hover'); hoverEl=null; } }
  function setMode(m){
    if(m!=='read' && mode==='read') hideReader();
    mode=m;
    unhover();
    if(m==='zoom'||m==='read'||m==='off') tip.classList.remove('on');
    vp.classList.toggle('pv-arm', m==='arm');
    vp.classList.toggle('pv-zoom', m==='zoom');
    var on=(m!=='off');
    bLens.classList.toggle('pv-on', on); bLens.setAttribute('aria-pressed', on?'true':'false');
    buildPanel();
  }
  function closeLens(){ var was=mode; setMode('off'); apply(true); if(was!=='off') say('أُغلقت العدسة'); }
  function zoomBy(d){ lens=clamp(Math.round((lens+d)*2)/2,1.5,5); apply(true); say('التكبير ×'+ar(lens.toFixed(lens%1?1:0)),1200); }
  function zoomAt(fx,fy,z){ cx=fx; cy=fy; lens=z||lens||2; setMode('zoom'); apply(true); }
  function zoomToBlock(b){
    geom(); var r=srect(b);
    var z=Math.min(G.vw*0.94/(r.w*G.S0), (G.vh*0.84)/(r.h*G.S0));
    z=clamp(Math.round(z*4)/4,1.5,4);
    cx=(r.x+r.w/2)/G.lw; cy=(r.y+r.h/2)/G.lh; lens=z;
    setMode('zoom'); apply(true);
  }

  /* ======================================================
     قارئ الفقرة — يعيد صياغة الأسطر لتملأ الشاشة
     ====================================================== */
  var reader=$('div'); reader.id='pv-reader';
  var sheet=$('div'); sheet.id='pv-sheet';
  var scroll=$('div','pv-scroll'), sizer=$('div'), inner=$('div','pv-inner');
  sizer.style.position='relative'; inner.style.position='absolute'; inner.style.top='0'; inner.style.right='0';
  sizer.appendChild(inner); scroll.appendChild(sizer); sheet.appendChild(scroll); reader.appendChild(sheet);
  document.body.appendChild(reader);
  reader.addEventListener('click',function(e){ if(e.target===reader) closeLens(); });
  /* منع عجلة القارئ من تقليب الشرائح */
  reader.addEventListener('wheel',function(e){ e.stopPropagation(); },{passive:true});
  reader.addEventListener('touchstart',function(e){ e.stopPropagation(); },{passive:true});
  reader.addEventListener('touchend',function(e){ e.stopPropagation(); },{passive:true});

  var rList=[], rIdx=0, rUser=0;   /* rUser: درجات تكبير الخط الإضافية */
  function cloneFor(b){
    var sl=slideOf(b), chain=[], p=b.parentElement;
    while(p && p!==sl){ chain.unshift(p); p=p.parentElement; }
    var root=$('div', sl.className); root.classList.add('slide'); root.classList.add('on');
    var cur=root;
    chain.forEach(function(a){
      var tag=a.tagName, d=document.createElement(/^(TABLE|TBODY|THEAD|TFOOT|TR|UL|OL)$/.test(tag)?tag:'div');
      d.className=a.className && typeof a.className==='string' ? a.className : '';
      if(!/^(TABLE|TBODY|THEAD|TFOOT|TR)$/.test(tag)) d.classList.add('pv-ctx');
      if(tag==='OL'){ d.setAttribute('start', String([].indexOf.call(a.children, chain[chain.indexOf(a)+1]||b)+1)); }
      cur.appendChild(d); cur=d;
    });
    var c=b.cloneNode(true);
    c.classList.add('pv-root');
    if(c.removeAttribute) c.removeAttribute('id');
    [].forEach.call(c.querySelectorAll('[id]'),function(x){ x.removeAttribute('id'); });
    [].forEach.call(c.querySelectorAll('.pv-hover'),function(x){ x.classList.remove('pv-hover'); });
    c.classList.remove('pv-hover');
    /* خلفية الفقرة إن كانت شفافة: نستعير لون خلفية أقرب أصل */
    cur.appendChild(c);
    return root;
  }
  function sheetBg(b){
    var e=b;
    while(e && e!==document.body){
      var bg=getComputedStyle(e).backgroundColor;
      if(bg && bg!=='transparent' && !/rgba\(\s*\d+,\s*\d+,\s*\d+,\s*0\s*\)/.test(bg)) return bg;
      if(e===stage) break; e=e.parentElement;
    }
    return '#fff';
  }
  function layoutReader(){
    var vw=window.innerWidth, vh=window.innerHeight;
    var top=(panel.offsetHeight||60)+28, padX=Math.round(Math.min(48,vw*0.03)), padY=Math.round(Math.min(36,vh*0.035));
    var W=Math.min(vw*0.95, 1800), Hmax=vh-top-24;
    sheet.style.width=W+'px';
    var w=W-padX*2, hmax=Hmax-padY*2;
    var wide=isMediaBlock(rList[rIdx]);
    /* أكبر تكبير يُبقي الفقرة كاملة على الشاشة، مع ألا يضيق السطر كثيرًا */
    var lo=0.4, hi=Math.min(3.0, w/(wide?260:330)), best=lo, it;
    for(it=0;it<18;it++){
      var m=(lo+hi)/2;
      inner.style.width=(w/m)+'px';
      if(inner.offsetHeight*m<=hmax){ best=m; lo=m; } else hi=m;
    }
    var z=best*Math.pow(1.15,rUser); z=clamp(z,0.35,5);
    inner.style.width=(w/z)+'px';
    inner.style.transform='scale('+z.toFixed(4)+')';
    var ch=inner.offsetHeight*z;
    sizer.style.width=w+'px'; sizer.style.height=ch+'px';
    scroll.style.padding=padY+'px '+padX+'px';
    sheet.style.height=Math.min(Hmax, ch+padY*2)+'px';
    reader.style.paddingTop=(top-24)+'px';
    scroll.scrollTop=0;
  }
  function showBlock(){
    var b=rList[rIdx]; if(!b) return;
    inner.innerHTML=''; inner.appendChild(cloneFor(b));
    sheet.style.background=sheetBg(b);
    buildPanel(); layoutReader();
  }
  function openReader(b){
    var sl=slideOf(b); rList=blocksOf(sl); rIdx=rList.indexOf(b);
    if(rIdx<0){
      /* أدرج الفقرة في موضعها بحسب ترتيب الشريحة، واحذف ما يحتويها أو تحتويه */
      rList=rList.filter(function(x){ return !x.contains(b) && !b.contains(x); });
      var k=0; while(k<rList.length && (rList[k].compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)) k++;
      rList.splice(k,0,b); rIdx=k;
    }
    tip.classList.remove('on');
    setMode('read'); reader.classList.add('on'); apply(false); showBlock();
  }
  function hideReader(){ reader.classList.remove('on'); inner.innerHTML=''; }
  function closeReader(){ hideReader(); mode='off'; }
  function readStep(d){
    var n=rIdx+d;
    if(n<0||n>=rList.length){ say(d>0?'هذه آخر فقرة في الشريحة':'هذه أول فقرة في الشريحة',1500); return; }
    rIdx=n; showBlock();
  }
  function readScale(d){ rUser=clamp(rUser+d,-3,4); ls('pvReadU',String(rUser)); layoutReader();
    if(rUser>0) say('الخط أكبر من حجم الملاءمة؛ مرّر داخل القارئ لرؤية الباقي',1800); }
  rUser=parseInt(ls('pvReadU')||'0',10)||0;
  window.addEventListener('resize',function(){ if(mode==='read') layoutReader(); });

  /* ======================================================
     الفأرة واللمس داخل الشريحة
     ====================================================== */
  var INTERACT='button,a,input,select,textarea,label,summary,[onclick],[role="button"],.opt,.ansBtn,[data-action]';
  function interactive(t){
    if(!t||t.nodeType!==1) t=t&&t.parentElement;
    if(!t) return false;
    if(t.closest(INTERACT)) return true;
    try{ return getComputedStyle(t).cursor==='pointer'; }catch(e){ return false; }
  }
  var ptrs={}, drag=null, moved=false, pinch=null, suppress=false;
  vp.addEventListener('pointerdown',function(e){
    if(mode!=='zoom') return;
    ptrs[e.pointerId]={x:e.clientX,y:e.clientY};
    var ids=Object.keys(ptrs);
    if(ids.length===2){
      var a=ptrs[ids[0]], b=ptrs[ids[1]];
      pinch={d:Math.hypot(a.x-b.x,a.y-b.y)||1, z:lens}; drag=null; return;
    }
    if(interactive(e.target) && e.pointerType==='mouse') return;
    drag={x:e.clientX,y:e.clientY,cx:cx,cy:cy}; moved=false;
    if(e.pointerType==='mouse') e.preventDefault();
  },true);
  window.addEventListener('pointermove',function(e){
    if(mode!=='zoom') return;
    if(ptrs[e.pointerId]){ ptrs[e.pointerId].x=e.clientX; ptrs[e.pointerId].y=e.clientY; }
    if(pinch){
      var ids=Object.keys(ptrs); if(ids.length<2) return;
      var a=ptrs[ids[0]], b=ptrs[ids[1]];
      lens=clamp(pinch.z*(Math.hypot(a.x-b.x,a.y-b.y)/pinch.d),1.25,5); apply(false); moved=true; return;
    }
    if(!drag) return;
    var dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(!moved && Math.abs(dx)+Math.abs(dy)<7) return;
    moved=true; vp.classList.add('pv-drag');
    cx=drag.cx-dx/(G.lw*G.S); cy=drag.cy-dy/(G.lh*G.S); apply(false);
  });
  function endPtr(e){
    delete ptrs[e.pointerId];
    if(Object.keys(ptrs).length<2) pinch=null;
    if(drag||moved){ vp.classList.remove('pv-drag'); if(moved){ suppress=true; setTimeout(function(){suppress=false;},60); } }
    drag=null;
  }
  window.addEventListener('pointerup',endPtr);
  window.addEventListener('pointercancel',endPtr);

  vp.addEventListener('click',function(e){
    if(mode==='off'||mode==='read') return;
    if(e.target.closest && e.target.closest('#bar,#prog')){ return; }
    if(mode==='zoom'){
      if(suppress){ e.preventDefault(); e.stopPropagation(); suppress=false; return; }
      if(interactive(e.target)) return;                     /* أزرار الإجابات تعمل داخل التكبير */
      e.preventDefault(); e.stopPropagation();
      var r=stage.getBoundingClientRect();
      cx=clamp((e.clientX-r.left)/r.width,0,1); cy=clamp((e.clientY-r.top)/r.height,0,1);
      apply(true); return;
    }
    /* mode==='arm' */
    e.preventDefault(); e.stopPropagation();
    var b=chooseBlock(e.target);
    if(b && !isMediaBlock(b) && !(e.target.closest && e.target.closest('svg,img,canvas,video'))){ openReader(b); return; }
    if(b){ zoomToBlock(b); return; }
    var rr=stage.getBoundingClientRect();
    zoomAt(clamp((e.clientX-rr.left)/rr.width,0,1), clamp((e.clientY-rr.top)/rr.height,0,1), 2);
  },true);

  vp.addEventListener('mousemove',function(e){
    if(mode!=='arm') return;
    var b=(e.target.closest&&e.target.closest('#bar,#prog'))?null:chooseBlock(e.target);
    if(b===hoverEl) return; unhover(); if(b){ hoverEl=b; b.classList.add('pv-hover'); }
  });
  vp.addEventListener('mouseleave',unhover);

  /* العجلة: تحريك داخل التكبير، ومع Ctrl تكبير/تصغير */
  vp.addEventListener('wheel',function(e){
    if(mode!=='zoom') return;
    e.preventDefault(); e.stopPropagation();
    if(e.ctrlKey||e.metaKey){ lens=clamp(lens*(e.deltaY<0?1.12:1/1.12),1.25,5); apply(false); return; }
    var k=(e.deltaMode===1)?32:1, dx=(e.shiftKey?e.deltaY:e.deltaX)*k, dy=(e.shiftKey?0:e.deltaY)*k;
    cx+=dx/(G.lw*G.S); cy+=dy/(G.lh*G.S); apply(false);
  },{capture:true,passive:false});
  /* اللمس: منع السحب من تقليب الشرائح أثناء التكبير */
  ['touchstart','touchmove','touchend'].forEach(function(ev){
    vp.addEventListener(ev,function(e){ if(mode==='zoom') e.stopPropagation(); },{capture:true,passive:true});
  });

  /* ======================================================
     لوحة المفاتيح
     ====================================================== */
  window.addEventListener('keydown',function(e){
    var t=e.target; if(t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
    var k=e.key, stop=function(){ e.preventDefault(); e.stopImmediatePropagation(); };
    if(k==='Escape' && mode!=='off'){ stop(); closeLens(); return; }
    if(mode==='zoom'){
      var px=0.22*G.vw/(G.lw*G.S), py=0.22*G.vh/(G.lh*G.S);
      if(k==='ArrowLeft'){ stop(); cx-=px; apply(true); }
      else if(k==='ArrowRight'){ stop(); cx+=px; apply(true); }
      else if(k==='ArrowUp'){ stop(); cy-=py; apply(true); }
      else if(k==='ArrowDown'){ stop(); cy+=py; apply(true); }
      else if(k==='+'||k==='='){ stop(); zoomBy(0.5); }
      else if(k==='-'||k==='_'){ stop(); zoomBy(-0.5); }
      return;
    }
    if(mode==='read'){
      if(k==='ArrowLeft'||k==='ArrowDown'){ stop(); readStep(1); }
      else if(k==='ArrowRight'||k==='ArrowUp'){ stop(); readStep(-1); }
      else if(k==='+'||k==='='){ stop(); readScale(1); }
      else if(k==='-'||k==='_'){ stop(); readScale(-1); }
      return;
    }
    if(mode==='off' && !reading() && !e.ctrlKey && !e.altKey && !e.metaKey){
      if(e.code==='KeyZ'){ stop(); armLens(); }
      else if(e.code==='KeyB'){ stop(); setFar(!far); }
    }
  },true);

  /* ======================================================
     أزرار الشريط
     ====================================================== */
  function mk(id,label,cls,title){
    var b=$('button','pv-b'+(cls?' '+cls:''),label); b.type='button'; b.id=id;
    if(title){ b.title=title; } b.setAttribute('aria-pressed','false'); return b;
  }
  var bFar=mk('bFar','عرض بعيد','', 'تكبير نصوص الشرائح للمشاهدة من بعيد (B)');
  var farCtl=$('span','pv-far-ctl');
  var bFm=mk('bFarMinus','أ−','pv-mini','تصغير مستوى العرض البعيد'), bFp=mk('bFarPlus','أ+','pv-mini','تكبير مستوى العرض البعيد');
  farCtl.appendChild(bFm); farCtl.appendChild(bFp);
  var bLens=mk('bLens','🔍 عدسة','', 'اضغط ثم اختر سطرًا أو صورة (Z)');
  var brand=document.getElementById('brand');
  [bFar,farCtl,bLens].forEach(function(x){ if(brand) bar.insertBefore(x,brand); else bar.appendChild(x); });
  bFar.addEventListener('click',function(){ setFar(!far); });
  bFm.addEventListener('click',function(){ farStep(-1); });
  bFp.addEventListener('click',function(){ farStep(1); });
  function fitBar(){
    bar.classList.remove('pv-tight');
    if(bar.scrollWidth>bar.clientWidth+2) bar.classList.add('pv-tight');
  }
  fitBar();
  function armLens(){ setMode('arm'); say('اضغط على السطر أو الفقرة لقراءتها مكبّرة، أو على الصورة لتكبيرها',3200); }
  bLens.addEventListener('click',function(e){ e.stopPropagation(); if(mode!=='off') closeLens(); else armLens(); });

  /* ============ عند تغيّر الشريحة ============ */
  var mo=new MutationObserver(function(m){
    for(var i=0;i<m.length;i++){
      var t=m[i].target;
      if(t.classList && t.classList.contains('slide') && t.classList.contains('on')){
        if(mode!=='off'){ setMode('off'); apply(false); }
        if(t.getAttribute('data-pvf')===null) tune(t);
      }
    }
  });
  for(var i=0;i<slides.length;i++) mo.observe(slides[i],{attributes:true,attributeFilter:['class']});

  /* ============ البدء ============ */
  apply(false);
  if(ls('pvFar')==='1') setFar(true,true); else tune(active());
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ retuneAll(); tune(active()); });
  window.PV={say:say,tune:tune,retune:function(){ retuneAll(); tune(active()); },apply:apply,later:later,blocksOf:blocksOf,bodyOf:bodyOf,
    baseSize:baseSize,clearF:clearF,fits:fits,snug:snug,setF:setF,isFar:function(){return far;},setFar:setFar,closeLens:function(){ if(mode!=='off') closeLens(); },mode:function(){return mode;},ar:ar};
}catch(err){ if(window.console) console.warn('present v3:', err); }
})();

// AIRCALL Aircon — small vanilla JS: mobile menu, dropdowns, tabs,
// blog filter/pagination, gallery lightbox (keyboard accessible)
(function(){
  var reduceMotion=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Mobile menu (aria-expanded/label sync, Escape, close on resize to desktop)
  var burger=document.querySelector('.burger'),menu=document.querySelector('.mobile-menu');
  function setMenu(open){
    if(!burger||!menu)return;
    menu.classList.toggle('open',open);
    burger.setAttribute('aria-expanded',open?'true':'false');
    burger.setAttribute('aria-label',open?'Close menu':'Open menu');
  }
  if(burger&&menu){
    burger.addEventListener('click',function(){setMenu(!menu.classList.contains('open'));});
    document.addEventListener('keydown',function(e){
      if(e.key==='Escape'&&menu.classList.contains('open')){setMenu(false);burger.focus();}
    });
    window.addEventListener('resize',function(){
      if(window.innerWidth>1020&&menu.classList.contains('open'))setMenu(false);
    });
  }

  // Desktop dropdowns: aria-expanded sync + Escape closes and refocuses
  document.querySelectorAll('nav.main li.has-dd').forEach(function(li){
    var top=li.querySelector('a.top');
    function set(open){if(top)top.setAttribute('aria-expanded',open?'true':'false');}
    li.addEventListener('mouseenter',function(){li.classList.remove('dd-hide');set(true);});
    li.addEventListener('mouseleave',function(){li.classList.remove('dd-hide');set(false);});
    li.addEventListener('focusin',function(){li.classList.remove('dd-hide');set(true);});
    li.addEventListener('focusout',function(e){
      if(!li.contains(e.relatedTarget)){li.classList.remove('dd-hide');set(false);}
    });
    li.addEventListener('keydown',function(e){
      if(e.key==='Escape'){li.classList.add('dd-hide');set(false);if(top)top.focus();}
    });
  });

  // Tabs (Rates page + any .tabs group)
  document.querySelectorAll('[data-tabs]').forEach(function(group){
    var btns=group.querySelectorAll('.tab-btn'),panels=group.querySelectorAll('.tab-panel');
    btns.forEach(function(btn){btn.addEventListener('click',function(){
      btns.forEach(function(b){b.classList.remove('active');});
      panels.forEach(function(p){p.classList.remove('active');});
      btn.classList.add('active');
      var panel=group.querySelector('#'+btn.getAttribute('data-target'));
      if(panel)panel.classList.add('active');
    });});
  });

  // Blog filter + pagination
  var list=document.getElementById('post-list');
  if(list){
    var cards=Array.prototype.slice.call(list.children);
    var pills=document.querySelectorAll('.pill[data-cat]');
    var perPage=9,page=1,cat='All';
    var prev=document.getElementById('pg-prev'),next=document.getElementById('pg-next'),info=document.getElementById('pg-info'),count=document.getElementById('post-count');
    function visible(){return cards.filter(function(c){return cat==='All'||c.getAttribute('data-cat')===cat;});}
    function render(){
      var vis=visible(),pages=Math.max(1,Math.ceil(vis.length/perPage));
      if(page>pages)page=pages;
      cards.forEach(function(c){c.style.display='none';});
      vis.slice((page-1)*perPage,page*perPage).forEach(function(c){c.style.display='';});
      if(info)info.textContent='Page '+page+' of '+pages;
      if(count)count.textContent=vis.length+' article'+(vis.length===1?'':'s');
      if(prev)prev.disabled=page<=1;
      if(next)next.disabled=page>=pages;
    }
    pills.forEach(function(p){p.addEventListener('click',function(){
      pills.forEach(function(x){x.classList.remove('active');x.setAttribute('aria-pressed','false');});
      p.classList.add('active');p.setAttribute('aria-pressed','true');
      cat=p.getAttribute('data-cat');page=1;render();
    });});
    function scrollToList(){
      window.scrollTo({top:list.offsetTop-120,behavior:reduceMotion?'auto':'smooth'});
    }
    if(prev)prev.addEventListener('click',function(){if(page>1){page--;render();scrollToList();}});
    if(next)next.addEventListener('click',function(){page++;render();scrollToList();});
    render();
  }

  // Gallery / before-after lightbox: click + Enter/Space, focus management,
  // scroll lock, Escape/backdrop close, focus returns to the figure
  var lb=document.getElementById('lightbox');
  if(lb){
    var lbBody=document.getElementById('lightbox-body'),lbCap=document.getElementById('lightbox-cap');
    var closeBtn=lb.querySelector('.close'),lastFocus=null;
    function open(fig){
      var img=fig.querySelector('img'),cap=fig.querySelector('figcaption');
      if(!img)return;
      lastFocus=fig;
      lbBody.innerHTML='';
      var clone=img.cloneNode(false);
      clone.removeAttribute('srcset');clone.removeAttribute('sizes');
      clone.setAttribute('loading','eager');
      lbBody.appendChild(clone);
      lbCap.textContent=cap?cap.textContent:'';
      lb.classList.add('open');
      document.body.classList.add('scroll-lock');
      if(closeBtn)closeBtn.focus();
    }
    function close(){
      if(!lb.classList.contains('open'))return;
      lb.classList.remove('open');
      document.body.classList.remove('scroll-lock');
      if(lastFocus&&lastFocus.focus)lastFocus.focus();
      lastFocus=null;
    }
    document.querySelectorAll('.lb-fig,.gallery figure,.ba-pair figure').forEach(function(fig){
      fig.addEventListener('click',function(){open(fig);});
      fig.addEventListener('keydown',function(e){
        if(e.key==='Enter'||e.key===' '||e.key==='Spacebar'){e.preventDefault();open(fig);}
      });
    });
    lb.addEventListener('click',function(e){if(e.target===lb||e.target===closeBtn)close();});
    document.addEventListener('keydown',function(e){
      if(!lb.classList.contains('open'))return;
      if(e.key==='Escape')close();
      if(e.key==='Tab'){e.preventDefault();if(closeBtn)closeBtn.focus();}
    });
  }
})();

// v2 motion: scroll reveal + smooth FAQ accordion
(function(){
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll reveal
  var targets=document.querySelectorAll(
    '.section-head,.card,.post-card,.step,.trust .item,.area-grid a,.gallery figure,'+
    '.faq details,.contact-card,.table-scroll,.empty-state,.note,.brand-grid span,.wide-card,.svc-hero');
  targets.forEach(function(el,i){
    el.classList.add('reveal');
    // gentle stagger within a group of siblings
    var sibs=el.parentElement?Array.prototype.indexOf.call(el.parentElement.children,el):0;
    el.style.setProperty('--d',Math.min(sibs,5)*0.04+'s');
  });
  if(reduce||!('IntersectionObserver' in window)){
    targets.forEach(function(el){el.classList.add('in');});
  }else{
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target);}
      });
    },{threshold:0.12,rootMargin:'0px 0px -40px 0px'});
    targets.forEach(function(el){io.observe(el);});
  }

  // Smooth FAQ open/close (native <details> kept for no-JS fallback)
  if(!reduce){
    document.querySelectorAll('.faq details').forEach(function(d){
      var summary=d.querySelector('summary'),body=d.querySelector('.a');
      if(!summary||!body)return;
      summary.addEventListener('click',function(e){
        e.preventDefault();
        if(d.open){
          body.style.height=body.scrollHeight+'px';
          requestAnimationFrame(function(){
            body.style.transition='height .32s ease';
            body.style.height='0px';
          });
          setTimeout(function(){d.open=false;body.style.height='';body.style.transition='';},330);
        }else{
          d.open=true;
          var h=body.scrollHeight;
          body.style.height='0px';
          requestAnimationFrame(function(){
            body.style.transition='height .32s ease';
            body.style.height=h+'px';
          });
          setTimeout(function(){body.style.height='';body.style.transition='';},340);
        }
      });
    });
  }
})();

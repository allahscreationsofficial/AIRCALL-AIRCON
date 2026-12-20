// AIRCALL Aircon — small vanilla JS: mobile menu, tabs, blog filter/pagination, gallery lightbox
(function(){
  // Mobile menu
  var burger=document.querySelector('.burger'),menu=document.querySelector('.mobile-menu');
  if(burger&&menu){burger.addEventListener('click',function(){var open=menu.classList.toggle('open');burger.setAttribute('aria-expanded',open);});}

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
      pills.forEach(function(x){x.classList.remove('active');});p.classList.add('active');
      cat=p.getAttribute('data-cat');page=1;render();
    });});
    if(prev)prev.addEventListener('click',function(){if(page>1){page--;render();window.scrollTo({top:list.offsetTop-120,behavior:'smooth'});}});
    if(next)next.addEventListener('click',function(){page++;render();window.scrollTo({top:list.offsetTop-120,behavior:'smooth'});});
    render();
  }

  // Gallery lightbox
  var lb=document.getElementById('lightbox');
  if(lb){
    var lbBody=document.getElementById('lightbox-body'),lbCap=document.getElementById('lightbox-cap');
    document.querySelectorAll('.gallery figure').forEach(function(fig){
      fig.addEventListener('click',function(){
        lbBody.innerHTML=fig.querySelector('.art').innerHTML;
        lbCap.textContent=fig.querySelector('figcaption').textContent;
        lb.classList.add('open');
      });
    });
    function close(){lb.classList.remove('open');}
    lb.addEventListener('click',function(e){if(e.target===lb||e.target.classList.contains('close'))close();});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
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

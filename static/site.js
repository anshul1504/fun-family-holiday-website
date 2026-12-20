const rail=document.querySelector('.rail');
if(rail) {
 const buttons=document.querySelectorAll('[data-step]');
 const refresh=()=>buttons.forEach(b=>b.disabled=b.dataset.step<0?rail.scrollLeft<2:rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2);
 buttons.forEach(b=>b.onclick=()=>rail.scrollBy({left:b.dataset.step*(rail.children[1].offsetLeft-rail.children[0].offsetLeft),behavior:'smooth'}));
 rail.addEventListener('scroll',refresh);
 window.addEventListener('resize',refresh);
 refresh();
}
const panel=document.querySelector('.panel');
if(panel){
 const date=panel.querySelector('input[type=date]');
 const today=new Date();
 if(date)date.min=new Date(today.getTime()-today.getTimezoneOffset()*60000).toISOString().slice(0,10);
 const tr=panel.querySelector('[name=travellers]');if(tr)tr.min=1;
 panel.onsubmit=()=>panel.querySelector('button').disabled=true;
 window.addEventListener('pageshow',()=>panel.querySelector('button').disabled=false);
 if(document.querySelector('.mobilequote')) new IntersectionObserver(([entry])=>document.querySelector('.mobilequote').hidden=entry.isIntersecting).observe(panel);
}
const slider=document.querySelector('#journeys');
if(slider){
 const carousel=new bootstrap.Carousel(slider,{interval:5500,pause:false,touch:true});
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 const rotate=()=>motion.matches?carousel.pause():carousel.cycle();
 rotate();
 motion.addEventListener('change',rotate);
 slider.addEventListener('focusin',e=>{if(e.target.matches('a'))carousel.pause()});
 slider.addEventListener('focusout',rotate);
 const search=document.getElementById('search');
 const bar=document.querySelector('.expand');
 const box=document.getElementById('enquire');
 const quick=box.querySelector('form');
 bar.setAttribute('aria-expanded',String(!box.hidden));
 const pairs={q:'destination',category:'trip_type',duration:'length'};
 for(const [from,to] of Object.entries(pairs)){
   search.elements[from].addEventListener('input',()=>quick.elements[to].value=search.elements[from].value);
 }
 quick.elements.destination.setAttribute('list','places');
 quick.elements.travellers.min=1;
 bar.onclick=()=>{
   box.hidden=!box.hidden;
   bar.setAttribute('aria-expanded',String(!box.hidden));
   if(!box.hidden){
     box.scrollIntoView({block:'nearest',behavior:'smooth'});
     quick.elements.destination.focus({preventScroll:true});
   }
 };
}
document.querySelectorAll('[data-hotel]').forEach(link=>{
 link.onclick=()=>{
   const field=document.getElementById('id_hotel');
   field.value=link.dataset.hotel;
   field.focus({preventScroll:true});
   document.getElementById('request').scrollIntoView({block:'start'});
   document.querySelector('.panel .alert')?.remove();
   return false;
 };
});
const checkout=document.getElementById('id_checkout');
if(checkout){
 const arrival=document.getElementById('id_departure');
 const updateCheckout=()=>{
   const date=new Date((arrival.value||arrival.min)+'T00:00:00Z');
   date.setUTCDate(date.getUTCDate()+1);
   checkout.min=date.toISOString().slice(0,10);
 };
 arrival.addEventListener('change',updateCheckout);
 updateCheckout();
}

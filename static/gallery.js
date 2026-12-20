(()=>{
const grid=document.querySelector('.mosaic');if(!grid)return;
const items=[...grid.children],size=()=>matchMedia('(max-width:650px)').matches?8:12;
const nav=document.createElement('nav');nav.className='pager';nav.setAttribute('aria-label','Gallery pages');grid.after(nav);
let page=1;
function render(scroll){
 const list=items.filter(i=>!i.hidden),per=size(),pages=Math.max(1,Math.ceil(list.length/per));
 page=Math.min(page,pages);
 items.forEach(i=>i.classList.add('off'));
 list.slice((page-1)*per,page*per).forEach(i=>i.classList.remove('off'));
 nav.replaceChildren();nav.hidden=pages<2;
 const add=(label,p,opts={})=>{const b=document.createElement('button');b.type='button';b.innerHTML=label;if(opts.aria)b.setAttribute('aria-label',opts.aria);if(opts.cur)b.setAttribute('aria-current','page');b.disabled=!!opts.dis;b.onclick=()=>{page=p;render(true)};nav.append(b)};
 add('<i class="bi bi-arrow-left"></i>',page-1,{aria:'Previous page',dis:page===1});
 for(let p=1;p<=pages;p++)add(p,p,{cur:p===page,aria:'Page '+p});
 add('<i class="bi bi-arrow-right"></i>',page+1,{aria:'Next page',dis:page===pages});
 const info=document.createElement('span');info.textContent=`${(page-1)*per+1}–${Math.min(page*per,list.length)} of ${list.length} photos`;nav.append(info);
 if(scroll)grid.scrollIntoView({behavior:'smooth',block:'start'});
}
document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{page=1;render()}));
addEventListener('resize',()=>render());
render();
})();

const lookup=document.querySelector('.lookup');
if(lookup){
 const cards=[...document.querySelectorAll('[data-place]')];
 lookup.addEventListener('input',()=>{
  const query=lookup.value.trim().toLowerCase();
  cards.forEach(card=>card.hidden=!card.dataset.place.toLowerCase().includes(query));
  const count=cards.filter(card=>!card.hidden).length;
  document.querySelector('.matches').textContent=count?count+' stays found':'No matches. You can still enquire about this hotel below.';
 });
}
const viewer=document.querySelector('#viewer');
if(viewer){
 const all=[...document.querySelectorAll('[data-picture]')];
 const detail=viewer.querySelector('a');
 let current;
 function show(item){
  current=item;
  viewer.querySelector('img').src=item.querySelector('img').src;
  viewer.querySelector('img').alt=item.dataset.picture;
  viewer.querySelector('span').textContent=item.dataset.picture;
  detail.hidden=!item.dataset.url;
  if(item.dataset.url) detail.href=item.dataset.url;
 }
 function move(step){
  const visible=all.filter(i=>!i.hidden);
  show(visible[(visible.indexOf(current)+step+visible.length)%visible.length]);
 }
 all.forEach(item=>item.onclick=()=>{show(item);viewer.showModal()});
 viewer.querySelector('.dismiss').onclick=()=>viewer.close();
 viewer.querySelectorAll('[data-move]').forEach(b=>b.onclick=()=>move(Number(b.dataset.move)));
 viewer.onkeydown=e=>{if(e.key==='ArrowLeft')move(-1); if(e.key==='ArrowRight')move(1)};
 const filters=document.querySelectorAll('[data-filter]');
 filters.forEach(b=>b.onclick=()=>{
   filters.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
   all.forEach(x=>x.hidden=b.dataset.filter!=='all'&&x.dataset.group!==b.dataset.filter);
 });
}
document.querySelectorAll('#navigation a').forEach(link=>{
 if(link.getAttribute('href')===location.pathname+location.search)link.classList.add('active');
});
const switches=document.querySelectorAll('[data-trips]');
function showTrips(type){
 const label=document.getElementById('trip-label');
 label.textContent='View '+type.toLowerCase()+' trips';
 label.parentElement.href='/tours/?category='+type;
 switches.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.trips===type)));
 document.querySelectorAll('.favourites .trip').forEach(card=>card.hidden=card.dataset.kind!==type);
}
if(switches.length){
 switches.forEach(b=>b.onclick=()=>showTrips(b.dataset.trips));
 showTrips('Domestic');
}

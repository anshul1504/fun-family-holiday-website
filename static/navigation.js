(()=>{
const header=document.querySelector('.topbar');
const menu=header.querySelector('#menu'), links=header.querySelector('#navigation');
const holidays=header.querySelector('#holiday-toggle'), panel=header.querySelector('#holiday-links');
const search=header.querySelector('#nav-search'), input=search.querySelector('input');
const results=header.querySelector('#matches');
const mobile=matchMedia('(max-width: 960px)');
function closeResults(){
 results.hidden=true;
 input.setAttribute('aria-expanded','false');
}
function showMenu(mode=''){
 const open=mobile.matches && !!mode;
 links.classList.toggle('open',open);
 menu.setAttribute('aria-expanded',String(open));
 menu.firstElementChild.className=open?'bi bi-x-lg':'bi bi-list';
 panel.hidden=mode!=='holidays';
 holidays.setAttribute('aria-expanded',String(!panel.hidden));
 closeResults();
}
function placeSearch(){
 showMenu();
 if(mobile.matches)links.prepend(search);
 else header.querySelector('.actions').prepend(search);
}
placeSearch();
mobile.addEventListener('change',placeSearch);
menu.onclick=()=>showMenu(links.classList.contains('open')?'':'menu');
holidays.onclick=()=>showMenu(panel.hidden?'holidays':'menu');
document.addEventListener('click',e=>{
 if(!header.contains(e.target)||e.target.closest('a'))showMenu();
 else if(!search.contains(e.target))closeResults();
});
document.addEventListener('focusin',e=>{
 if(!header.contains(e.target))showMenu();
 else if(!panel.hidden&&!e.target.closest('.holiday-nav')&&e.target!==menu)showMenu('menu');
 if(!search.contains(e.target))closeResults();
});
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape')return;
 if(!results.hidden){input.focus();closeResults();e.preventDefault()}
 else if(!panel.hidden){showMenu('menu');holidays.focus()}
 else if(links.classList.contains('open')){showMenu();menu.focus()}
});
let pending;
let options=[];
function suggest(){
 const q=input.value.trim().toLowerCase();
 if(!options.length)return;
 const hits=options.filter(x=>!q||x.key.includes(q)).slice(0,5);
 results.replaceChildren();
 const heading=document.createElement('strong');
 heading.textContent=q?(hits.length?'Matching trips & hotels':'No matching trips or hotels'):'Popular searches';
 results.append(heading);
 for(const item of hits){
  const link=document.createElement('a');
  link.href=item.url;
  const img=document.createElement('img');img.src=item.image;img.alt='';
  const copy=document.createElement('span');copy.textContent=item.name;
  const note=document.createElement('small');note.textContent=item.note;
  copy.append(note);link.append(img,copy);results.append(link);
 }
 if(!hits.length){
  const link=document.createElement('a');link.href='/plan/';link.textContent='Request a custom trip ↗';results.append(link);
 }
 results.hidden=false;input.setAttribute('aria-expanded','true');
}
input.addEventListener('focus',async()=>{
 if(!pending) pending=fetch('/search-options/').then(r=>r.json()).catch(()=>{pending=null;return []});
 options=await pending;
 if(document.activeElement===input)suggest();
});
input.addEventListener('input',suggest);
input.addEventListener('click',suggest);
search.onsubmit=e=>{
 const q=input.value.trim().toLowerCase();
 const hits=options.filter(x=>x.key.includes(q));
 if(!q){e.preventDefault();return}
 if(hits.length&&hits.every(x=>x.url.startsWith('/hotels/'))){
  e.preventDefault();location.href=hits[0].url;
 }
};
search.addEventListener('keydown',e=>{
 if(!['ArrowDown','ArrowUp'].includes(e.key))return;
 if(results.hidden)suggest();
 const nodes=[input,...results.querySelectorAll('a')];
 e.preventDefault();
 nodes[(nodes.indexOf(document.activeElement)+(e.key==='ArrowDown'?1:-1)+nodes.length)%nodes.length].focus();
});
window.addEventListener('pageshow',()=>showMenu());
})();

const days=[...document.querySelectorAll('.trip-day')];
const expand=document.querySelector('#toggle-days');
function updateLabel(){
 expand.textContent=days.every(d=>d.open)?'Collapse all':'Expand all';
}
days.forEach(d=>d.addEventListener('toggle',updateLabel));
expand.addEventListener('click',()=>{
 const state=days.some(d=>!d.open);
 days.forEach(d=>d.open=state);
 updateLabel();
});
const opened=new Set();
window.addEventListener('beforeprint',()=>{
 document.querySelectorAll('.tripbody details:not([open])').forEach(d=>{opened.add(d);d.open=true});
 document.querySelectorAll('.experience img').forEach(img=>img.loading='eager');
});
window.addEventListener('afterprint',()=>{opened.forEach(d=>d.open=false);opened.clear()});
document.querySelector('.printtrip').onclick=()=>window.print();

document.getElementById('copybio').addEventListener('click',async()=>{let t=document.getElementById('speakerbio').textContent;try{await navigator.clipboard.writeText(t);document.getElementById('copystatus').textContent='Copied.'}catch(e){let r=document.createRange();r.selectNodeContents(document.getElementById('speakerbio'));let s=window.getSelection();s.removeAllRanges();s.addRange(r);document.getElementById('copystatus').textContent='Biography selected. Copy it using your keyboard.'}});

// Featured items count toward the five visible updates. Older items remain accessible.
const newsList=document.getElementById('news-list'), newsToggle=document.getElementById('news-toggle');
let expandedNews=false;
function refreshNews(){
 const items=[...newsList.querySelectorAll('.update')];
 const byDate=(a,b)=>(b.querySelector('time')?.dateTime||'').localeCompare(a.querySelector('time')?.dateTime||'');
 items.sort(byDate);
 const featured=items.filter(el=>el.dataset.featured==='true').slice(0,3);
 const ordered=[...featured,...items.filter(el=>!featured.includes(el))];
 ordered.forEach((el,i)=>{
   let label=el.querySelector('.featured-label');
   if(featured.includes(el)&&!label){label=document.createElement('span');label.className='featured-label';label.textContent='Featured';el.querySelector('time').append(label);}
   else if(!featured.includes(el)&&label) label.remove();
   el.hidden=!expandedNews&&i>=3;
   newsList.append(el);
 });
 newsToggle.hidden=items.length<=3;
 newsToggle.textContent=expandedNews?'Show recent updates':'View all updates';
 newsToggle.setAttribute('aria-expanded',String(expandedNews));
 updateScrollButtons(newsList);
}
function updateScrollButtons(el){
 document.querySelectorAll('[data-scroll-target="'+el.id+'"]').forEach(btn=>{
   btn.disabled=Number(btn.dataset.direction)<0?el.scrollTop<=1:el.scrollTop+el.clientHeight>=el.scrollHeight-2;
 });
}
document.querySelectorAll('.scroll-list').forEach(el=>{
 el.addEventListener('scroll',()=>updateScrollButtons(el),{passive:true});
 new ResizeObserver(()=>updateScrollButtons(el)).observe(el);
});
document.querySelectorAll('[data-scroll-target]').forEach(btn=>btn.addEventListener('click',()=>{
 const el=document.getElementById(btn.dataset.scrollTarget);
 el.scrollBy({top:Number(btn.dataset.direction)*Math.max(120,el.clientHeight*.8)});
}));
newsToggle.addEventListener('click',()=>{expandedNews=!expandedNews;refreshNews();if(!expandedNews)newsList.scrollTop=0;});
refreshNews();

// Speaking: the large photo, its caption and the list of engagements move together.
(()=>{
 const track=document.getElementById('talks-track'),list=document.getElementById('talks-list'),controls=document.getElementById('talks-controls');
 if(!track||!list)return;
 const slides=[...track.children],picks=[...list.querySelectorAll('.talk-pick')],steps=[...controls.querySelectorAll('button')];
 const calm=matchMedia('(prefers-reduced-motion:reduce)');
 let current=0,target=null,timer;
 function mark(i){
   current=i;
   picks.forEach((b,n)=>n===i?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));
   steps.forEach(b=>{b.disabled=Number(b.dataset.step)<0?i===0:i===slides.length-1;});
   // Scroll only the list, never the page.
   const item=picks[i].getBoundingClientRect(),box=list.getBoundingClientRect(),behavior=calm.matches?'auto':'smooth';
   const top=item.top<box.top?item.top-box.top:item.bottom>box.bottom?item.bottom-box.bottom:0;
   const left=item.left<box.left?item.left-box.left:item.right>box.right?item.right-box.right:0;
   if(top||left)list.scrollBy({top,left,behavior});
 }
 function show(i){
   i=Math.max(0,Math.min(slides.length-1,i));
   const near=Math.abs(i-current)===1&&!calm.matches;
   target=i;mark(i);
   track.scrollTo({left:slides[i].offsetLeft-slides[0].offsetLeft,behavior:near?'smooth':'auto'});
 }
 const nearest=()=>Math.max(0,Math.min(slides.length-1,Math.round(track.scrollLeft/(slides[0].offsetWidth||1))));
 track.addEventListener('scroll',()=>{
   clearTimeout(timer);timer=setTimeout(()=>{target=null;const i=nearest();if(i!==current)mark(i);},120);
   if(target===null){const i=nearest();if(i!==current)mark(i);}
 },{passive:true});
 picks.forEach((b,i)=>b.addEventListener('click',()=>show(i)));
 steps.forEach(b=>b.addEventListener('click',()=>show(current+Number(b.dataset.step))));
 controls.hidden=false;mark(0);
})();

const search=document.getElementById('bibliography-search'); if(search)search.addEventListener('input',()=>{const q=search.value.trim().toLowerCase();let n=0;document.querySelectorAll('#bibliography-list li').forEach(li=>{li.hidden=!li.textContent.toLowerCase().includes(q);if(!li.hidden)n++});document.getElementById('bib-count').textContent=n+' results';});
const dialog=document.getElementById('photo-dialog');document.querySelectorAll('[data-photo]').forEach(b=>b.addEventListener('click',()=>{dialog.querySelector('img').src=b.dataset.photo;dialog.querySelector('img').alt=b.dataset.alt;dialog.showModal()}));dialog.querySelector('button').addEventListener('click',()=>dialog.close());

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
refreshNews();updateScrollButtons(document.getElementById('event-list'));

const search=document.getElementById('bibliography-search'); if(search)search.addEventListener('input',()=>{const q=search.value.trim().toLowerCase();let n=0;document.querySelectorAll('#bibliography-list li').forEach(li=>{li.hidden=!(li.textContent+' '+(li.dataset.authors||'')).toLowerCase().includes(q);if(!li.hidden)n++});document.getElementById('bib-count').textContent=n+' results';});
const dialog=document.getElementById('photo-dialog');document.querySelectorAll('[data-photo]').forEach(b=>b.addEventListener('click',()=>{dialog.querySelector('img').src=b.dataset.photo;dialog.querySelector('img').alt=b.dataset.alt;dialog.showModal()}));dialog.querySelector('button').addEventListener('click',()=>dialog.close());

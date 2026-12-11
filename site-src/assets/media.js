/* All content remains accessible without JS. Embed the player only on request. */
(()=>{
 const toggle=document.getElementById('media-toggle');
 if(toggle){
   const items=[...document.querySelectorAll('[data-media-extra]')];
   const setExpanded=expanded=>{
     items.forEach(el=>el.hidden=!expanded);
     toggle.setAttribute('aria-expanded',String(expanded));
     toggle.textContent=expanded?'Show selected media coverage':'View all media coverage';
   };
   setExpanded(false);toggle.hidden=false;
   toggle.addEventListener('click',()=>setExpanded(toggle.getAttribute('aria-expanded')!=='true'));
 }
 document.querySelectorAll('.media-logo').forEach(img=>{
   const fallback=()=>{img.hidden=true};
   img.addEventListener('error',fallback);
   if(img.complete&&!img.naturalWidth)fallback();
 });
 document.querySelectorAll('.lecture-play').forEach(link=>link.addEventListener('click',event=>{
   if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
   const id=link.dataset.video;
   if(!/^[A-Za-z0-9_-]{11}$/.test(id))return;
   event.preventDefault();
   const start=Math.max(0,parseInt(link.dataset.start||'0',10)||0);
   const frame=document.createElement('iframe');
   frame.title=link.dataset.title;
   frame.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&start='+start;
   frame.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
   frame.allowFullscreen=true;
   frame.referrerPolicy='strict-origin-when-cross-origin';
   link.replaceWith(frame);frame.focus();
 }));
})();

/* Home: carosello hero, partenze, rotta, tre modi. Richiede viaggi.js e site.js */
/* hero: i viaggi segnati «vetrina» in viaggi.json */
const vetrina=viaggi.filter(v=>v.vetrina);
const bg=$("#heroBg");
vetrina.forEach((v,i)=>{const im=new Image();im.src=v.hero;im.alt="";if(i===0)im.className="on";im.fetchPriority=i===0?"high":"low";bg.appendChild(im)});
let cur=0,timer;
function fillHero(v){
  $("#hTitle").textContent=v.titolo;$("#hSub").textContent=v.sub;
  $("#hData").innerHTML=`<span><em>Date</em><strong>${v.date}</strong></span>`;
  $("#hMeta").innerHTML=`<span><em>Durata</em><strong>${durata(v)}</strong></span><span><em>${v.prezzo.startsWith("€")?"Quota da":"Quota"}</em><strong>${v.prezzo}</strong></span>`;
  $("#hLink").href=`viaggio-${v.id}.html`;
}
function renderHero(i,first){
  cur=(i+vetrina.length)%vetrina.length;const v=vetrina[cur];
  [...bg.children].forEach((im,k)=>im.classList.toggle("on",k===cur));
  const t=$("#heroText");
  const apply=()=>{fillHero(v);t.classList.remove("swap")};
  if(first||reduce)apply();else{t.classList.add("swap");setTimeout(apply,380)}
  const others=[1,2,3,4].map(k=>vetrina[(cur+k)%vetrina.length]);
  $("#heroCards").innerHTML=others.map(o=>`<button class="hcard" data-id="${o.id}" aria-label="Mostra ${o.nome}"><img src="${o.card}" alt=""><div><small>${o.g} ${o.m}</small><b>${o.titolo}</b></div></button>`).join("");
  $("#hBar").style.left=(cur*100/vetrina.length)+"%";$("#hBar").style.width=(100/vetrina.length)+"%";
  $("#hCount").innerHTML=String(cur+1).padStart(2,"0")+`<span> / ${String(vetrina.length).padStart(2,"0")}</span>`;
}
$("#heroCards").addEventListener("click",e=>{const b=e.target.closest(".hcard");if(!b)return;renderHero(vetrina.findIndex(v=>v.id===b.dataset.id));restart()});
$("#hPrev").onclick=()=>{renderHero(cur-1);restart()};
$("#hNext").onclick=()=>{renderHero(cur+1);restart()};
function restart(){clearInterval(timer);if(!reduce)timer=setInterval(()=>renderHero(cur+1),8000)}
const hero=$(".hero");
hero.addEventListener("mouseenter",()=>clearInterval(timer));
hero.addEventListener("mouseleave",restart);
hero.addEventListener("focusin",()=>clearInterval(timer));
/* altezza costante: titolo dimensionato sul più lungo, spazi riservati per sottotitolo e meta */
function fitHero(){
  const h1=$("#hTitle"),sub=$("#hSub"),meta=$("#hMeta"),head=$("#hHead");
  [h1,sub,meta,head].forEach(el=>el.style.minHeight="");
  h1.style.removeProperty("--h1");h1.style.fontSize="";
  const base=parseFloat(getComputedStyle(h1).fontSize);
  let size=base;
  const fits=()=>h1.scrollWidth<=h1.clientWidth+1 && h1.offsetHeight<=size*1*2+4;
  vetrina.forEach(v=>{
    h1.textContent=v.titolo;h1.style.fontSize=size+"px";
    while(!fits()&&size>28){size-=2;h1.style.fontSize=size+"px"}
  });
  h1.style.fontSize=size+"px";
  let hh=0,hs=0,hm=0;
  vetrina.forEach(v=>{
    fillHero(v);
    hh=Math.max(hh,head.offsetHeight);hs=Math.max(hs,sub.offsetHeight);hm=Math.max(hm,meta.offsetHeight);
  });
  head.style.minHeight=hh+"px";sub.style.minHeight=hs+"px";meta.style.minHeight=hm+"px";
  fillHero(vetrina[cur]);
}
let rz;addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(fitHero,150)});
renderHero(0,true);fitHero();restart();
if(document.fonts)document.fonts.ready.then(fitHero);

/* partenze */
const track=$("#track");
track.innerHTML=viaggi.map(tripCard).join("");
/* titoli delle partenze su una riga: stessa misura per tutti, adattata al più lungo */
function fitTrip(){const hs=[...track.querySelectorAll(".trip h3")];if(!hs.length)return;
  track.style.setProperty("--trip-h","25px");
  let r=1;hs.forEach(h=>{if(h.scrollWidth>h.clientWidth)r=Math.min(r,h.clientWidth/h.scrollWidth)});
  track.style.setProperty("--trip-h",Math.max(15,Math.floor(25*r*10)/10-.3)+"px")}
fitTrip();addEventListener("resize",fitTrip);if(document.fonts)document.fonts.ready.then(fitTrip);
const tBar=$("#tBar");
function prog(){const max=track.scrollWidth-track.clientWidth;const w=max>0?track.clientWidth/track.scrollWidth*100:100;tBar.style.width=w+"%";tBar.style.left=(max>0?track.scrollLeft/max*(100-w):0)+"%"}
track.addEventListener("scroll",prog,{passive:true});addEventListener("resize",prog);prog();
const step=()=>(track.querySelector(".trip:not([hidden])")?.offsetWidth||300)+22;
$("#tPrev").onclick=()=>track.scrollBy({left:-step(),behavior:reduce?"auto":"smooth"});
$("#tNext").onclick=()=>track.scrollBy({left:step(),behavior:reduce?"auto":"smooth"});
document.querySelectorAll(".tab").forEach(b=>b.addEventListener("click",()=>{
  document.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-pressed",x===b));
  const f=b.dataset.f;track.querySelectorAll(".trip").forEach(c=>c.hidden=!(f==="tutti"||c.dataset.f.includes(f)));
  track.scrollLeft=0;prog();
}));

/* tre modi: schede impilate */
(()=>{const st=$("#modiStack");if(!st)return;const cs=[...st.querySelectorAll(".modo")];
 const act=c=>cs.forEach(x=>x.classList.toggle("on",x===c));
 cs.forEach(c=>{c.addEventListener("mouseenter",()=>act(c));c.addEventListener("focusin",()=>act(c));c.addEventListener("click",()=>act(c))});})();

/* popup newsletter: compare poco dopo il caricamento della home.
   Non ricompare per 14 giorni dopo la chiusura, mai più dopo l'iscrizione (memoria nel browser del visitatore). */
(()=>{const d=$("#popNews");if(!d||!d.showModal)return;
  const K="sa-popup-news",GIORNI=14;
  const leggi=()=>{try{return JSON.parse(localStorage.getItem(K)||"null")}catch{return null}};
  const scrivi=v=>{try{localStorage.setItem(K,JSON.stringify(v))}catch{}};
  const st=leggi();
  if(st&&(st.iscritto||Date.now()-st.chiuso<GIORNI*864e5))return;
  const chiudi=()=>{d.classList.remove("aperto");setTimeout(()=>d.close(),300)};
  d.addEventListener("close",()=>{if(!(leggi()||{}).iscritto)scrivi({chiuso:Date.now()})});
  d.querySelector(".pop-chiudi").addEventListener("click",chiudi);
  d.querySelector(".pop-dopo").addEventListener("click",chiudi);
  d.addEventListener("click",e=>{if(e.target===d)chiudi()});
  d.querySelector("#popNewsForm").addEventListener("submit",e=>{e.preventDefault();scrivi({iscritto:true});
    const f=e.target;f.querySelector("small").textContent="Grazie! Ci sentiamo alla prossima mail.";f.querySelector(".campo").hidden=true;d.querySelector(".pop-dopo").hidden=true;setTimeout(chiudi,2200)});
  /* anche l'iscrizione dal box in fondo alla pagina conta */
  document.querySelectorAll(".chiusura .news").forEach(f=>f.addEventListener("submit",()=>scrivi({iscritto:true})));
  setTimeout(()=>{if(document.querySelector("dialog[open]"))return;d.showModal();requestAnimationFrame(()=>d.classList.add("aperto"))},1500);
})();

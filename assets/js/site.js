/* Sabbie Arabe — script condivisi da tutte le pagine */
const $=s=>document.querySelector(s);
const $$=s=>[...document.querySelectorAll(s)];
const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;

/* nav: trasparente sull'immagine d'apertura, opaca dopo 10px di scroll */
const nav=$("#nav");
const onScroll=()=>nav.classList.toggle("solid",scrollY>10||nav.classList.contains("fisso"));
addEventListener("scroll",onScroll,{passive:true});onScroll();
$("#burger").addEventListener("click",e=>{const m=$("#menu");const o=m.classList.toggle("open");e.currentTarget.setAttribute("aria-expanded",o);nav.classList.toggle("solid",o||scrollY>10)});

/* card di un viaggio di gruppo (home, pagina Viaggi, schede) */
function tripCard(v){return `<a class="trip" href="viaggio-${v.id}" data-f="${v.f.join(" ")}">
  <div class="img"><img src="${v.card}" alt="" loading="lazy"><div class="data"><b>${v.g}</b><small>${v.m}</small></div>${v.stato?`<span class="stato">${v.stato}</span>`:""}</div>
  <p class="area">${v.area}</p><h3>${v.nome}</h3>
  <div class="info"><span>${durata(v)}</span><span>${quota(v)}</span></div></a>`}
const durata=v=>v.giorni?v.giorni+" giorni":"Durata su richiesta";
const quota=v=>v.prezzo.startsWith("€")?`da <strong>${v.prezzo}</strong>`:"Quota su richiesta";

/* titoli delle card su una riga: stessa misura per tutti, adattata al più lungo */
function fitTitles(box){const hs=[...box.querySelectorAll(".trip h3")].filter(h=>h.offsetParent);if(!hs.length)return;
  box.style.setProperty("--trip-h","25px");
  let r=1;hs.forEach(h=>{if(h.scrollWidth>h.clientWidth)r=Math.min(r,h.clientWidth/h.scrollWidth)});
  box.style.setProperty("--trip-h",Math.max(15,Math.floor(25*r*10)/10-.3)+"px")}

/* filtri per area (pulsanti .tab con data-f) */
function setupTabs(group,box,after){group.querySelectorAll(".tab").forEach(b=>b.addEventListener("click",()=>{
  group.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-pressed",x===b));
  const f=b.dataset.f;box.querySelectorAll(".trip").forEach(c=>c.hidden=!(f==="tutti"||c.dataset.f.includes(f)));
  const vuoto=box.parentElement.querySelector(".vuoto");if(vuoto)vuoto.hidden=!!box.querySelector(".trip:not([hidden])");
  if(after)after();
}))}

/* carosello orizzontale di card con frecce e barra di avanzamento */
function setupTrack(track,prev,next,bar){
  const prog=()=>{const max=track.scrollWidth-track.clientWidth;const w=max>0?track.clientWidth/track.scrollWidth*100:100;bar.style.width=w+"%";bar.style.left=(max>0?track.scrollLeft/max*(100-w):0)+"%"};
  track.addEventListener("scroll",prog,{passive:true});addEventListener("resize",prog);prog();
  const step=()=>((track.querySelector(".trip:not([hidden])")||track.firstElementChild)?.offsetWidth||300)+22;
  prev.onclick=()=>track.scrollBy({left:-step(),behavior:reduce?"auto":"smooth"});
  next.onclick=()=>track.scrollBy({left:step(),behavior:reduce?"auto":"smooth"});
  return prog;
}

/* rotta tratteggiata animata che unisce le tappe (home, Chi sono) */
function drawRotta(){
  const w=$("#rottaWrap"),path=$("#rottaPath");if(!w)return;
  const r=w.getBoundingClientRect();
  const pts=[...w.querySelectorAll(".punto")].map(el=>{const b=el.getBoundingClientRect();return[b.left-r.left+b.width/2,b.top-r.top+b.height/2]});
  const vert=Math.abs(pts[1][0]-pts[0][0])<10;
  let d=`M${pts[0][0]},${pts[0][1]}`;
  for(let i=1;i<pts.length;i++){const[x0,y0]=pts[i-1],[x1,y1]=pts[i];
    d+=vert?` C${x0},${(y0+y1)/2} ${x1},${(y0+y1)/2} ${x1},${y1}`:(y1>y0?` C${x1-(x1-x0)*.2},${y0} ${x1-(x1-x0)*.25},${y1} ${x1},${y1}`:` C${(x0+x1)/2},${y0} ${(x0+x1)/2},${y1} ${x1},${y1}`)}
  if(!vert){const[xl,yl]=pts[pts.length-1];d+=` C${xl+120},${yl} ${r.width+60},${yl-70} ${r.width+160},${yl-90}`}
  path.setAttribute("d",d);
  const mp=$("#rottaMaskPath");mp.setAttribute("d",d);
  const len=Math.ceil(path.getTotalLength())+20;
  mp.style.strokeDasharray=len;
  if(!w.classList.contains("on")&&w.classList.contains("anim"))mp.style.strokeDashoffset=len;
}
if($("#rottaWrap")&&!reduce&&"IntersectionObserver" in window){
  const w=$("#rottaWrap");w.classList.add("anim");
  const io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){io.disconnect();drawRotta();
    requestAnimationFrame(()=>requestAnimationFrame(()=>{w.classList.add("on");$("#rottaMaskPath").style.strokeDashoffset=0}))}},{threshold:.35});
  io.observe(w);
}
if($("#rottaWrap")){addEventListener("resize",drawRotta);drawRotta();if(document.fonts)document.fonts.ready.then(drawRotta)}

/* comparsa morbida allo scroll: aggiungere la classe .rivela (ritardo opzionale con --d) */
const rivelaIO="IntersectionObserver" in window&&!reduce?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("visto");rivelaIO.unobserve(e.target)}}),{threshold:.12,rootMargin:"0px 0px -6% 0px"}):null;
function rivela(root){(root||document).querySelectorAll(".rivela:not(.visto)").forEach(el=>rivelaIO?rivelaIO.observe(el):el.classList.add("visto"))}
rivela();

/* niente parole sole a capo: lega con uno spazio unificatore le ultime due parole di paragrafi e titoli */
function legaUltime(root){
  (root||document).querySelectorAll("p,li,dd,blockquote,figcaption,h1,h2,h3,.lead").forEach(el=>{
    if(el.dataset.legato)return;el.dataset.legato=1;
    const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n,ultimo=null;
    while((n=w.nextNode()))if(n.textContent.trim())ultimo=n;
    if(!ultimo)return;
    const t=ultimo.textContent,fine=t.replace(/\s+$/,"").length,i=t.lastIndexOf(" ",fine-1),j=t.lastIndexOf(" ",i-1);
    /* lega solo se le due parole insieme restano corte: un blocco lungo nei titoli grandi verrebbe spezzato a metà parola */
    if(i>0&&fine-i<=16&&fine-j<=20)ultimo.textContent=t.slice(0,i)+" "+t.slice(i+1);
  });
}
legaUltime();

/* newsletter: ogni form .news iscrive l'email alla lista Mailchimp di Silvia.
   Usa il modulo incorporato di Mailchimp (indirizzo pubblico, nessuna chiave nel sito).
   La lista non usa il doppio consenso: l'iscrizione vale subito, senza mail di conferma. */
const MAILCHIMP="https://sabbiearabe.us15.list-manage.com/subscribe/post?u=e94d3a0ec0f33ce0bad2379d8&id=a5ad3fb845&f_id=00f399e1f0";/* Mailchimp > Audience > Signup forms > Embedded forms: l'indirizzo in action="..." */
function iscriviNewsletter(email){return new Promise((ok,ko)=>{
  if(!MAILCHIMP)return ko(new Error("newsletter non collegata"));
  const cb="mc"+Date.now()+Math.floor(Math.random()*1e4),tag=document.createElement("script");
  const fine=()=>{delete window[cb];tag.parentNode&&tag.parentNode.removeChild(tag);clearTimeout(t)};
  const t=setTimeout(()=>{fine();ko(new Error("nessuna risposta"))},12000);
  window[cb]=r=>{fine();ok(r)};
  tag.onerror=()=>{fine();ko(new Error("rete"))};
  tag.src=MAILCHIMP.replace("/subscribe/post?","/subscribe/post-json?")+"&EMAIL="+encodeURIComponent(email)+"&b_e94d3a0ec0f33ce0bad2379d8_a5ad3fb845=&c="+cb;
  document.head.appendChild(tag)})}
$$("form.news").forEach(f=>f.addEventListener("submit",async e=>{e.preventDefault();
  const nota=f.querySelector("small"),btn=f.querySelector("button"),mail=f.querySelector("input[type=email]");
  btn.disabled=true;nota.textContent="Un momento…";
  try{const r=await iscriviNewsletter(mail.value.trim());
    const gia=/already|già/i.test(r.msg||"");
    if(r.result==="success"||gia){
      nota.textContent=gia?"Questa email è già iscritta: grazie!":"Grazie per l'iscrizione! Ci sentiamo alla prossima newsletter.";
      f.querySelector(".campo").hidden=true;f.dispatchEvent(new CustomEvent("iscritto"));
    }else if(/captcha/i.test(r.msg||"")){
      /* Mailchimp a volte chiede di dimostrare di non essere un robot: si completa sulla sua pagina */
      nota.textContent="Manca un ultimo passaggio: ";
      const vai=document.createElement("button");vai.type="button";vai.className="news-vai";
      vai.textContent="completa l'iscrizione su Mailchimp";
      vai.addEventListener("click",()=>{
        const m=document.createElement("form");m.method="post";m.action=MAILCHIMP;m.target="_blank";m.hidden=true;
        for(const[k,v]of[["EMAIL",mail.value.trim()],["b_e94d3a0ec0f33ce0bad2379d8_a5ad3fb845",""]]){const i=document.createElement("input");i.name=k;i.value=v;m.appendChild(i)}
        document.body.appendChild(m);m.submit();m.parentNode.removeChild(m);
        nota.textContent="Completa l'iscrizione nella pagina di Mailchimp che si è aperta. Grazie!"});
      nota.appendChild(vai);
    }else nota.textContent=(r.msg||"").replace(/<[^>]*>/g,"").replace(/^\d+\s*-\s*/,"").trim()||"Qualcosa non ha funzionato, riprova tra poco.";
  }catch{nota.textContent="Qualcosa non ha funzionato, riprova tra poco."}
  btn.disabled=false}));

/* Contatti: scelta della partenza per i viaggi di gruppo, precompilazione dai link (?viaggio=oman, ?servizio=su-misura&destinazione=Egitto), invio */
(()=>{
  const form=$("#modulo");if(!form)return;
  const sel=$("#viaggio");
  viaggi.forEach(v=>sel.insertAdjacentHTML("beforeend",`<option value="${v.k}">${v.nome} · ${v.date}</option>`));
  const rigaViaggio=$("#riga-viaggio");
  const aggiorna=()=>{rigaViaggio.hidden=form.servizio.value!=="Viaggio di gruppo"};
  form.querySelectorAll('input[name="servizio"]').forEach(r=>r.addEventListener("change",aggiorna));
  const q=new URLSearchParams(location.search);
  const mappa={"gruppo":"s-gruppo","su-misura":"s-misura","travel-planning":"s-planning"};
  const scelto=viaggi.find(v=>v.id===q.get("viaggio")||v.k===q.get("viaggio"));
  if(scelto){$("#s-gruppo").checked=true;sel.value=scelto.k}
  else if(mappa[q.get("servizio")])$("#"+mappa[q.get("servizio")]).checked=true;
  if(q.get("destinazione"))$("#esperienza").value=`Mi piacerebbe un viaggio in ${q.get("destinazione")}. `;
  aggiorna();

  const esito=$("#esito");
  form.addEventListener("submit",async e=>{
    e.preventDefault();esito.classList.remove("errore");
    const primo=[...form.querySelectorAll("[required]")].find(c=>c.type==="checkbox"?!c.checked:!c.value.trim()||!c.checkValidity());
    if(primo){esito.classList.add("errore");esito.textContent=primo.type==="checkbox"?"Per inviare la richiesta serve il consenso al trattamento dei dati.":primo.type==="email"&&primo.value?"Controlla l'indirizzo email.":"Compila tutti i campi con l'asterisco.";primo.focus();return}
    const d=new FormData(form);
    if(!rigaViaggio.hidden&&sel.value)d.set("viaggio",sel.options[sel.selectedIndex].text);else d.delete("viaggio");
    const endpoint=form.dataset.endpoint;
    if(endpoint){
      const btn=form.querySelector('button[type="submit"]');btn.disabled=true;
      try{const r=await fetch(endpoint,{method:"POST",body:new URLSearchParams(d),headers:{Accept:"application/json"}});if(!r.ok)throw 0;
        form.reset();aggiorna();esito.textContent="Grazie! Ti ho appena inviato una mail di conferma: ti contatterò al più presto per parlare del tuo viaggio."}
      catch{esito.classList.add("errore");esito.textContent="Non sono riuscita a inviare la richiesta. Scrivimi a "+form.dataset.email+"."}
      finally{btn.disabled=false}
      return}
    const et={servizio:"Interesse",viaggio:"Partenza",nome:"Nome",cognome:"Cognome",cellulare:"Cellulare",email:"Email",persone:"In quanti siamo",esperienza:"Il viaggio che sogniamo"};
    const corpo=Object.keys(et).filter(k=>d.get(k)).map(k=>`${et[k]}: ${d.get(k)}`).join("\n");
    location.href=`mailto:${form.dataset.email}?subject=${encodeURIComponent("Richiesta dal sito: "+d.get("servizio"))}&body=${encodeURIComponent(corpo)}`;
    esito.textContent="Si è aperta la tua app di posta con la richiesta già scritta: controllala e inviala.";
  });
})();

/* Scheda viaggio: carosello delle altre partenze. Richiede viaggi.js e site.js */
(()=>{const track=$("#track");if(!track)return;
  track.innerHTML=viaggi.filter(v=>v.id!==track.dataset.escludi).map(tripCard).join("");
  const fit=()=>fitTitles(track);fit();addEventListener("resize",fit);if(document.fonts)document.fonts.ready.then(fit);
  setupTrack(track,$("#tPrev"),$("#tNext"),$("#tBar"));
})();

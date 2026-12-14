/* Modulo contatti — funzione Vercel (Node).
   Invia la richiesta a Silvia e una risposta automatica a chi scrive, tramite Resend (https://resend.com).
   Variabili d'ambiente da impostare su Vercel:
     RESEND_API_KEY  chiave API di Resend (il dominio sabbiearabe.it va verificato su Resend)
     MAIL_FROM       mittente, es. "Sabbie Arabe <info@sabbiearabe.it>"
     MAIL_TO         chi riceve le richieste, es. info@sabbiearabe.it
   Poi nella pagina contatti: data-endpoint="/api/contatto". */
const OBBLIGATORI = ["nome", "cognome", "cellulare", "email", "persone", "esperienza"];

module.exports = async (req, res) => {
  if (req.method !== "POST") { res.setHeader("Allow", "POST"); return res.status(405).json({ ok: false }); }
  const b = req.body || {};
  if (b.sito) return res.status(200).json({ ok: true }); // campo trappola compilato: quasi certamente spam
  const val = k => String(b[k] || "").trim();
  if (OBBLIGATORI.some(k => !val(k)) || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(val("email"))) return res.status(400).json({ ok: false });

  const KEY = process.env.RESEND_API_KEY;
  const DA = process.env.MAIL_FROM || "Sabbie Arabe <info@sabbiearabe.it>";
  const A = process.env.MAIL_TO || "info@sabbiearabe.it";
  if (!KEY) return res.status(500).json({ ok: false });

  const invia = mail => fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify(mail),
  }).then(r => { if (!r.ok) throw new Error("Resend " + r.status); });

  const righe = [
    ["Interesse", val("servizio")], ["Partenza", val("viaggio")],
    ["Nome", `${val("nome")} ${val("cognome")}`], ["Cellulare", val("cellulare")], ["Email", val("email")],
    ["In quanti sono", val("persone")], ["Il viaggio che sognano", val("esperienza")],
  ].filter(r => r[1]);

  const risposta = `Ciao ${val("nome")},

grazie per avermi scritto e per aver condiviso con me la tua idea di viaggio.

Ho ricevuto la tua richiesta: ti contatterò personalmente nei prossimi giorni per parlarne insieme e capire come dare forma al tuo viaggio.

Se nel frattempo vuoi aggiungere qualcosa, puoi rispondere direttamente a questa mail.

A presto,
Silvia

Sabbie Arabe — Viaggi tra culture e civiltà
info@sabbiearabe.it`;

  try {
    await invia({ from: DA, to: [A], reply_to: val("email"), subject: `Nuova richiesta dal sito: ${val("nome")} ${val("cognome")}`, text: righe.map(([k, v]) => `${k}: ${v}`).join("\n") });
    await invia({ from: DA, to: [val("email")], reply_to: A, subject: "Ho ricevuto la tua richiesta — Sabbie Arabe", text: risposta });
    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error(e);
    return res.status(502).json({ ok: false });
  }
};

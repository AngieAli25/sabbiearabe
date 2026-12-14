# Pannello viaggi di Sabbie Arabe

Django + Unfold. Silvia gestisce da qui i viaggi: partenze, quote, testi, programma giorno per giorno e foto.
Le modifiche compaiono sul sito entro un paio di minuti, senza rifare il deploy.

## Come funziona

Il sito e il pannello sono due progetti Vercel collegati alla stessa repository:

| Progetto Vercel | Cartella | Cosa fa |
|---|---|---|
| sito (quello che c'è già) | radice della repo | pagine statiche, form contatti (`api/contatto.js`) |
| **sabbiearabe-admin** (nuovo) | `backend/` | pannello su `/admin`, schede viaggio e `viaggi.js` generati dal database |

Il `vercel.json` del sito gira al pannello due tipi di indirizzi, così chi visita resta su sabbiearabe.it:

- `/viaggio-<indirizzo>.html` → la scheda del viaggio, letta dal database;
- `/assets/js/viaggi.js` → l'elenco delle partenze usato da home, pagina Viaggi e modulo contatti;
- `/admin` e `/static` → il pannello stesso, così Silvia entra da **https://sabbiearabe.vercel.app/admin**.

L'HTML delle schede è in `viaggi/sito.py`. È lo stesso codice usato da `strumenti/genera-viaggi.py` per avere le pagine in locale.
Le partenze già concluse spariscono da sole dal sito.

## Messa online (una volta sola)

Prima va online il pannello, poi il sito: senza pannello le schede viaggio del sito non si aprono.

1. **Nuovo progetto** su Vercel: Add New → Project → la repo `sabbiearabe` → *Root Directory* `backend` → nome **sabbiearabe-admin**.
   Il nome conta: è l'indirizzo scritto nel `vercel.json` del sito (`https://sabbiearabe-admin.vercel.app`). Se ne usi un altro, cambialo anche lì.
2. **Database**: Storage → Marketplace → Neon (Postgres), collegato al progetto. Imposta da sola `DATABASE_URL`.
3. **Foto**: Storage → Blob → nuovo archivio con accesso *public*, collegato al progetto. Imposta da sola `BLOB_READ_WRITE_TOKEN`.
4. **Variabili** (Settings → Environment Variables), vedi `.env.esempio`:
   - `SECRET_KEY`: una stringa lunga e casuale, per esempio da `python3 -c "import secrets; print(secrets.token_urlsafe(50))"`;
   - `SITO_URL`: l'indirizzo del sito, `https://sabbiearabe.vercel.app` (con un dominio vero, quello);
   - `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `ADMIN_EMAIL`: l'utente di Silvia, creato al primo deploy (la password poi si cambia dal pannello);
   - `ALLOWED_HOSTS`: solo per domini in più, es. `www.sabbiearabe.it` quando il sito avrà il dominio vero (separati da virgola).
5. **Deploy** del pannello. A ogni deploy parte `python manage.py prepara`: aggiorna il database, crea l'utente se manca e, solo la prima volta, carica i 13 viaggi attuali da `viaggi/dati_iniziali.json`.
6. Controlla che `https://sabbiearabe-admin.vercel.app/viaggio/algeri-tadrart` mostri la scheda, poi fai il deploy del sito.

## In locale

```bash
cd backend
uv sync
uv run python manage.py prepara        # crea db.sqlite3 e carica i viaggi
uv run python manage.py createsuperuser
uv run python manage.py runserver 8010
```

Il pannello è su http://127.0.0.1:8010/admin. Per vedere il sito con i dati del pannello, dalla cartella del sito:

```bash
python3 strumenti/genera-viaggi.py --da http://127.0.0.1:8010
```

Con `--da https://sabbiearabe-admin.vercel.app --salva-json` si scaricano i dati online anche in `strumenti/viaggi.json`, come copia di riserva.

Test: `uv run python manage.py test`.

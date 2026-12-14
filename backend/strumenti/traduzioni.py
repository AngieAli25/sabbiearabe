"""Traduzioni italiane delle voci di Unfold (che non ha l'italiano).

Dopo una modifica:  python strumenti/traduzioni.py   (riscrive locale/it/LC_MESSAGES/django.mo)
"""
import struct
from pathlib import Path

T = {
    "General": "Dati del viaggio",
    "Filters": "Filtri",
    "Apply Filters": "Applica i filtri",
    "Clear all filters": "Togli tutti i filtri",
    "Reset filters": "Azzera i filtri",
    "Type to search": "Cerca…",
    "Search apps and models...": "Cerca…",
    "Welcome back to": "Bentornata in",
    "Welcome": "Benvenuta",
    "Return to site": "Torna al sito",
    "View site": "Vai al sito",
    "View on site": "Vedi sul sito",
    "Recent actions": "Ultime modifiche",
    "Recent searches": "Ricerche recenti",
    "History": "Storia",
    "Add": "Aggiungi",
    "Add row": "Aggiungi riga",
    "Add another %(verbose_name)s": "Aggiungi: %(verbose_name)s",
    "Create new record": "Aggiungi",
    "Save": "Salva",
    "Save and add another": "Salva e aggiungi un altro",
    "Save and continue editing": "Salva e continua",
    "Save and view": "Salva e mostra",
    "Save as new": "Salva come nuovo",
    "Delete": "Elimina",
    "Cancel": "Annulla",
    "Close": "Chiudi",
    "Clear": "Svuota",
    "Clear selection": "Deseleziona",
    "Select": "Seleziona",
    "Select action to run": "Scegli un'azione",
    "Run": "Esegui",
    "Run the selected action": "Esegui l'azione scelta",
    "Show all": "Mostra tutti",
    "All": "Tutti",
    "All applications": "Tutte le sezioni",
    "Yes": "Sì",
    "No": "No",
    "True": "Sì",
    "False": "No",
    "Unknown": "Non indicato",
    "Next": "Avanti",
    "Previous": "Indietro",
    "Go back": "Indietro",
    "No results found": "Nessun risultato",
    "Nothing matched your search": "La ricerca non ha trovato nulla",
    "This page yielded into no results.": "Nessun risultato in questa pagina.",
    "No data": "Nessun dato",
    "Toggle sidebar": "Mostra o nascondi il menu",
    "Toggle dark/light mode": "Tema chiaro o scuro",
    "Toggle password visibility": "Mostra la password",
    "Light": "Chiaro",
    "Dark": "Scuro",
    "System": "Come il computer",
    "Log out": "Esci",
    "Log in": "Accedi",
    "Log in again": "Accedi di nuovo",
    "Change password": "Cambia password",
    "Forgotten your login credentials?": "Hai dimenticato le credenziali?",
    "Choose file to upload": "Scegli il file da caricare",
    "Image preview": "Anteprima",
    "Click to download": "Scarica",
    "This item will be deleted.": "Questo elemento verrà eliminato.",
    "Yes, I’m sure": "Sì, sono sicura",
    "No, take me back": "No, torna indietro",
    "Remove from sorting": "Togli dall'ordinamento",
    "Toggle sorting": "Cambia ordinamento",
    "Date": "Data",
    "Date from": "Dal",
    "Date to": "Al",
    "From": "Da",
    "To": "A",
    "Changed by": "Modificato da",
    "Action": "Azione",
    "Date/time": "Data e ora",
    "User": "Utente",
    "Comment": "Commento",
    "Home": "Inizio",
    "Thanks for spending some quality time with the web site today.": "Grazie, a presto!",
    "You have been successfully logged out from the administration": "Sei uscita dal pannello",
}


def scrivi_mo(traduzioni, destinazione):
    voci = sorted({"": "Content-Type: text/plain; charset=UTF-8\n", **traduzioni}.items())
    ids = b"".join(k.encode() + b"\0" for k, _ in voci)
    strs = b"".join(v.encode() + b"\0" for _, v in voci)
    n = len(voci)
    inizio_ids = 7 * 4 + 16 * n
    inizio_strs = inizio_ids + len(ids)
    tab_ids, tab_strs, o1, o2 = [], [], 0, 0
    for k, v in voci:
        tab_ids += [len(k.encode()), inizio_ids + o1]
        tab_strs += [len(v.encode()), inizio_strs + o2]
        o1 += len(k.encode()) + 1
        o2 += len(v.encode()) + 1
    testa = struct.pack("Iiiiiii", 0x950412DE, 0, n, 7 * 4, 7 * 4 + 8 * n, 0, 0)
    destinazione.write_bytes(testa + struct.pack(f"{2 * n}i", *tab_ids) + struct.pack(f"{2 * n}i", *tab_strs) + ids + strs)


if __name__ == "__main__":
    file = Path(__file__).resolve().parent.parent / "locale/it/LC_MESSAGES/django.mo"
    file.parent.mkdir(parents=True, exist_ok=True)
    scrivi_mo(T, file)
    print("scritto", file)

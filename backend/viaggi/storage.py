"""Archivio delle foto su Vercel Blob (attivo quando c'è BLOB_READ_WRITE_TOKEN).

Il nome salvato nel database è direttamente l'indirizzo pubblico della foto,
così il sito la usa senza passaggi intermedi.
"""
import mimetypes
import posixpath

from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.utils.text import get_valid_filename
from vercel.blob import sync as blob


@deconstructible
class BlobStorage(Storage):
    def _save(self, name, content):
        content.seek(0)
        cartella, file = posixpath.split(name)
        percorso = posixpath.join(cartella, get_valid_filename(file))
        risultato = blob.put_blob(
            percorso,
            content.read(),
            access="public",
            content_type=getattr(content, "content_type", None) or mimetypes.guess_type(percorso)[0],
            add_random_suffix=True,
            cache_control_max_age=31536000,
        )
        return risultato.url

    def delete(self, name):
        if name:
            blob.delete_blob(name)

    def exists(self, name):
        return False  # ogni caricamento riceve un nome unico

    def url(self, name):
        return name

    def get_available_name(self, name, max_length=None):
        return name

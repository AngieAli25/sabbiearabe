"""Passa all'SDK di Vercel Blob gli header della richiesta.

Con il collegamento Blob "nuovo" (BLOB_STORE_ID, senza BLOB_READ_WRITE_TOKEN) l'SDK
si autentica con il token OIDC che Vercel mette nell'header x-vercel-oidc-token.
"""
from vercel.headers import set_headers


def header_vercel(get_response):
    def middleware(request):
        set_headers({k.lower(): v for k, v in request.headers.items()})
        try:
            return get_response(request)
        finally:
            set_headers(None)

    return middleware

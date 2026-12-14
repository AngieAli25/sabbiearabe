from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, reverse_lazy
from django.views.generic import RedirectView

from viaggi import views

urlpatterns = [
    path("", views.home),
    # la pagina iniziale del pannello è direttamente l'elenco dei viaggi
    path("admin/", RedirectView.as_view(url=reverse_lazy("admin:viaggi_programma_changelist")), name="inizio"),
    path("admin/", admin.site.urls),
    path("viaggi.js", views.viaggi_js, name="viaggi_js"),
    path("viaggio/<slug:slug>", views.scheda, name="scheda"),
    path("api/programmi.json", views.esporta, name="esporta"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from datetime import date

from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.utils.html import format_html
from unfold.admin import ModelAdmin, StackedInline, TabularInline
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import Giorno, InfoPratica, Partenza, Programma, Tema


class PartenzaInline(TabularInline):
    model = Partenza
    extra = 0
    tab = True
    ordering_field = "posizione"
    hide_ordering_field = True
    fields = ["inizio", "fine", "ricorrente", "giorni", "stato", "nota"]
    verbose_name_plural = "Partenze"


class TemaInline(StackedInline):
    model = Tema
    extra = 0
    tab = True
    ordering_field = "posizione"
    hide_ordering_field = True
    fields = ["titolo", "testo"]


class GiornoInline(StackedInline):
    model = Giorno
    extra = 0
    tab = True
    ordering_field = "posizione"
    hide_ordering_field = True
    fields = [("giorno", "titolo"), "testo", "pasti"]


class InfoPraticaInline(StackedInline):
    model = InfoPratica
    extra = 0
    tab = True
    ordering_field = "posizione"
    hide_ordering_field = True
    fields = ["titolo", "testo"]


@admin.register(Programma)
class ProgrammaAdmin(ModelAdmin):
    list_display = ["nome", "area", "prossima_partenza", "quota", "pubblicato", "vetrina"]
    list_filter = ["pubblicato", "vetrina", "paese"]
    search_fields = ["nome", "titolo", "area"]
    prepopulated_fields = {"slug": ["nome"]}
    inlines = [PartenzaInline, TemaInline, GiornoInline, InfoPraticaInline]
    save_on_top = True
    warn_unsaved_form = True
    readonly_fields = ["anteprima_foto"]
    fieldsets = [
        ("Presentazione", {
            "classes": ["tab"],
            "fields": ["nome", "titolo", "nome_lungo", "sottotitolo", "tipo", "slug", ("pubblicato", "vetrina")],
        }),
        ("Dove", {
            "classes": ["tab"],
            "fields": ["area", "paese", ("nord_africa", "mediterraneo", "oriente")],
        }),
        ("Quota e dettagli", {
            "classes": ["tab"],
            "fields": ["prezzo", "nota_quota", "singola", "gruppo", "impegno"],
        }),
        ("Foto", {
            "classes": ["tab"],
            "fields": ["anteprima_foto", "foto", "foto_card", "foto_alt", "foto_file", "card_file"],
        }),
        ("Testi della scheda", {
            "classes": ["tab"],
            "description": "Se questi campi e le schede «Punti forti», «Programma» e «Informazioni pratiche» sono vuoti, "
                           "la pagina del viaggio mostra solo date e quota e invita a chiedere il programma.",
            "fields": ["intro", "comprende", "non_comprende"],
        }),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("partenze")

    @display(description="prossima partenza")
    def prossima_partenza(self, obj):
        oggi = date.today()
        future = [p for p in obj.partenze.all() if not p.passata(oggi)]
        if not future:
            return "—"
        future.sort(key=lambda p: p.inizio or date.max)
        return future[0].date_testo()

    @display(description="quota")
    def quota(self, obj):
        return obj.prezzo

    @display(description="foto attuale")
    def anteprima_foto(self, obj):
        v = obj.come_dizionario() if obj.pk else {}
        if not v:
            return "—"
        from .sito import completa
        completa(v)
        from django.conf import settings
        url = lambda u: u if u.startswith("http") else f"{settings.SITO_URL}/{u}"
        return format_html(
            '<div style="display:flex;gap:12px;flex-wrap:wrap">'
            '<figure style="margin:0"><img src="{}" style="height:120px;border-radius:8px"><figcaption>grande</figcaption></figure>'
            '<figure style="margin:0"><img src="{}" style="height:120px;border-radius:8px"><figcaption>card</figcaption></figure></div>',
            url(v["hero"]), url(v["card"]),
        )


# utenti e gruppi con la grafica di Unfold
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


admin.site.site_header = admin.site.site_title = "Sabbie Arabe"
admin.site.index_title = "Gestione viaggi"

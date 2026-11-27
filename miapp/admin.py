from django.contrib import admin
from .models import ejemplo, empleado, Resena, TipoEntrada, CompraTicket

admin.site.register(ejemplo)
admin.site.register(empleado)
admin.site.register(Resena)
admin.site.register(TipoEntrada)


@admin.register(CompraTicket)
class CompraTicketAdmin(admin.ModelAdmin):
    list_display = (
        "folio", "comprador", "correo", "fecha_visita", "cantidad",
        "total", "estado", "tarjeta_marca", "tarjeta_ultimos4",
        "correo_enviado", "fecha_compra",
    )
    list_filter = ("estado", "correo_enviado", "fecha_visita")
    search_fields = ("folio", "comprador", "correo")
    readonly_fields = ("folio", "fecha_compra", "fecha_envio_correo", "error_correo")

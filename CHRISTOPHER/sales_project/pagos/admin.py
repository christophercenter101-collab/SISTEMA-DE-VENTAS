from django.contrib import admin
from .models import PagoFactura


@admin.register(PagoFactura)
class PagoFacturaAdmin(admin.ModelAdmin):
    list_display = ['id', 'factura', 'fecha', 'valor', 'fecha_registro']
    list_filter = ['fecha']
    search_fields = ['factura__id']

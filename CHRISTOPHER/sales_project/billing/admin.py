from django.contrib import admin
from .models import *


@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo', 'fecha_creacion']
    search_fields = ['nombre']
    list_filter = ['activo']


@admin.register(GrupoProducto)
class GrupoProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'contacto', 'correo', 'activo']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'marca', 'grupo', 'precio_unitario', 'stock']
    list_filter = ['marca', 'grupo']
    filter_horizontal = ['proveedores']


class PerfilClienteInline(admin.StackedInline):
    model = PerfilCliente
    extra = 0
    can_delete = False


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['cedula', 'apellidos', 'nombres', 'correo']
    inlines = [PerfilClienteInline]


class DetalleFacturaInline(admin.TabularInline):
    model = DetalleFactura
    extra = 1


@admin.register(Factura)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'fecha_factura', 'total']
    inlines = [DetalleFacturaInline]


@admin.register(CuentaBancaria)
class CuentaBancariaAdmin(admin.ModelAdmin):
    list_display = ['get_banco_display', 'titular', 'numero_cuenta', 'tipo_cuenta', 'activa']
    list_filter = ['banco', 'activa']


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'fecha_creacion', 'estado', 'total', 'metodo_pago', 'paypal_order_id']
    list_filter = ['estado', 'metodo_pago']
    search_fields = ['usuario__username', 'paypal_order_id']
    inlines = [ItemPedidoInline]
    actions = ['marcar_como_pagado']

    @admin.action(description='Marcar como PAGADO (confirmar transferencia y descontar stock)')
    def marcar_como_pagado(self, request, queryset):
        from django.utils import timezone
        confirmados = 0
        for pedido in queryset.exclude(estado='pagado'):
            for item in pedido.items.select_related('producto'):
                producto = item.producto
                producto.stock = max(0, producto.stock - item.cantidad)
                producto.save(update_fields=['stock'])
            pedido.estado = 'pagado'
            pedido.fecha_pago = timezone.now()
            pedido.save(update_fields=['estado', 'fecha_pago'])
            confirmados += 1
        self.message_user(request, f'{confirmados} pedido(s) confirmados como pagados y stock descontado.')

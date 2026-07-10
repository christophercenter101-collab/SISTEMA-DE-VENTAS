from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    # Inicio
    path('', views.inicio, name='inicio'),

    # Auth
    path('registro/', views.VistaRegistro.as_view(), name='registro'),

    # Marca (FBV)
    path('marcas/', views.lista_marcas, name='lista_marcas'),
    path('marcas/crear/', views.crear_marca, name='crear_marca'),
    path('marcas/<int:pk>/editar/', views.editar_marca, name='editar_marca'),
    path('marcas/<int:pk>/eliminar/', views.eliminar_marca, name='eliminar_marca'),

    # GrupoProducto
    path('grupos/', views.ListaGruposProducto.as_view(), name='lista_grupos'),
    path('grupos/crear/', views.CrearGrupoProducto.as_view(), name='crear_grupo'),
    path('grupos/<int:pk>/editar/', views.EditarGrupoProducto.as_view(), name='editar_grupo'),
    path('grupos/<int:pk>/eliminar/', views.EliminarGrupoProducto.as_view(), name='eliminar_grupo'),

    # Cuentas Bancarias (métodos de pago)
    path('cuentas-bancarias/', views.ListaCuentasBancarias.as_view(), name='lista_cuentas_bancarias'),
    path('cuentas-bancarias/crear/', views.CrearCuentaBancaria.as_view(), name='crear_cuenta_bancaria'),
    path('cuentas-bancarias/<int:pk>/editar/', views.EditarCuentaBancaria.as_view(), name='editar_cuenta_bancaria'),
    path('cuentas-bancarias/<int:pk>/eliminar/', views.EliminarCuentaBancaria.as_view(), name='eliminar_cuenta_bancaria'),

    # Proveedor
    path('proveedores/', views.ListaProveedores.as_view(), name='lista_proveedores'),
    path('proveedores/crear/', views.CrearProveedor.as_view(), name='crear_proveedor'),
    path('proveedores/<int:pk>/editar/', views.EditarProveedor.as_view(), name='editar_proveedor'),
    path('proveedores/<int:pk>/eliminar/', views.EliminarProveedor.as_view(), name='eliminar_proveedor'),

    # Producto
    path('productos/', views.ListaProductos.as_view(), name='lista_productos'),
    path('productos/crear/', views.CrearProducto.as_view(), name='crear_producto'),
    path('productos/<int:pk>/editar/', views.EditarProducto.as_view(), name='editar_producto'),
    path('productos/<int:pk>/eliminar/', views.EliminarProducto.as_view(), name='eliminar_producto'),

    # Cliente
    path('clientes/', views.ListaClientes.as_view(), name='lista_clientes'),
    path('clientes/crear/', views.CrearCliente.as_view(), name='crear_cliente'),
    path('clientes/<int:pk>/editar/', views.EditarCliente.as_view(), name='editar_cliente'),
    path('clientes/<int:pk>/eliminar/', views.EliminarCliente.as_view(), name='eliminar_cliente'),

    # Factura (FBV)
    path('facturas/', views.lista_facturas, name='lista_facturas'),
    path('facturas/crear/', views.crear_factura, name='crear_factura'),
    path('facturas/<int:pk>/', views.detalle_factura, name='detalle_factura'),
    path('facturas/<int:pk>/eliminar/', views.eliminar_factura, name='eliminar_factura'),

    # Tienda / Compras (online, carrito, PayPal)
    path('tienda/', views.tienda, name='tienda'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/actualizar/<int:producto_id>/', views.actualizar_carrito, name='actualizar_carrito'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/paypal/procesar/', views.procesar_pago_paypal, name='procesar_pago_paypal'),
    path('checkout/transferencia/<str:banco>/', views.crear_pedido_transferencia, name='crear_pedido_transferencia'),
    path('checkout/tarjeta-ficticia/', views.crear_pedido_tarjeta_ficticia, name='crear_pedido_tarjeta_ficticia'),
    path('checkout/credito-cliente/', views.crear_pedido_credito_cliente, name='crear_pedido_credito_cliente'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
    path('mis-pedidos/<int:pk>/', views.detalle_pedido, name='detalle_pedido'),

    # Gestión de Pedidos (staff: Administrador/Vendedor)
    path('pedidos/', views.GestionPedidos.as_view(), name='gestion_pedidos'),
    path('pedidos/<int:pk>/confirmar-pago/', views.confirmar_pago_pedido, name='confirmar_pago_pedido'),

    # API - Obtener precio de producto
    path('api/producto/<int:producto_id>/precio/', views.api_precio_producto, name='api_precio_producto'),

    # DESCARGAS PDF Y EXCEL
    path('facturas/<int:pk>/pdf/', views.descargar_pdf, name='descargar_pdf'),
    path('facturas/<int:pk>/excel/', views.descargar_excel, name='descargar_excel'),
]

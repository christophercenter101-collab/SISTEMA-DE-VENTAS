from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
    path('pendientes/', views.compras_pendientes, name='compras_pendientes'),
    path('factura/<int:factura_id>/registrar/', views.registrar_pago, name='registrar_pago'),
    path('factura/<int:factura_id>/historial/', views.historial_pagos, name='historial_pagos'),
    path('<int:pk>/editar/', views.editar_pago, name='editar_pago'),
    path('<int:pk>/eliminar/', views.eliminar_pago, name='eliminar_pago'),
]
from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    
    # Autenticación
    path('registro/', views.VistaRegistro.as_view(), name='registro'),
    path('registro/enviar-codigo/', views.ajax_enviar_codigo_email, name='ajax_enviar_codigo_email'),
    path('registro/verificar-codigo/', views.ajax_verificar_codigo_email, name='ajax_verificar_codigo_email'),
    path('login/', views.VistaLogin.as_view(), name='login'),
    path('logout/', views.VistaLogout.as_view(), name='logout'),

    # Usuarios
    path('usuarios/', views.ListaUsuarios.as_view(), name='lista_usuarios'),
    path('usuarios/<int:pk>/editar/', views.EditarUsuario.as_view(), name='editar_usuario'),
    path('usuarios/<int:pk>/eliminar/', views.EliminarUsuario.as_view(), name='eliminar_usuario'),

    # Roles
    path('roles/', views.ListaRoles.as_view(), name='lista_roles'),
    path('roles/crear/', views.CrearRol.as_view(), name='crear_rol'),
    path('roles/<int:pk>/editar/', views.EditarRol.as_view(), name='editar_rol'),
    path('roles/<int:pk>/eliminar/', views.EliminarRol.as_view(), name='eliminar_rol'),

    # Permisos
    path('permisos/', views.ListaPermisos.as_view(), name='lista_permisos'),
    path('permisos/crear/', views.CrearPermiso.as_view(), name='crear_permiso'),
    path('permisos/<int:pk>/editar/', views.EditarPermiso.as_view(), name='editar_permiso'),
    path('permisos/<int:pk>/eliminar/', views.EliminarPermiso.as_view(), name='eliminar_permiso'),
    path('permisos/matriz/', views.MatrizPermisos.as_view(), name='matriz_permisos'),
    path('permisos/matriz/', views.MatrizPermisos.as_view(), name='matriz_permisos'),

    path('usuarios/crear/', views.CrearUsuario.as_view(), name='crear_usuario'),

    path('verificar-cuenta/', views.VistaVerificarCuenta.as_view(), name='verificar_cuenta'),
    path('verificar-cuenta/reenviar/', views.VistaReenviarCodigo.as_view(), name='reenviar_codigo'),
    
]

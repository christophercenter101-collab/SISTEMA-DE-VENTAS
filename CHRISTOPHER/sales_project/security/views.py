from django import forms
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User, Group, Permission
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView, DeleteView

from shared.mixins import GroupRequiredMixin
from .forms import FormularioRegistro, FormularioEditarUsuario, FormularioRol
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.views import View

from .models import CodigoVerificacion, generar_y_enviar_codigo, CodigoVerificacionEmail, generar_y_enviar_codigo_email
from itertools import groupby

@require_POST
def ajax_enviar_codigo_email(request):
    email = request.POST.get('email', '').strip().lower()

    if not email:
        return JsonResponse({'ok': False, 'error': 'Ingresa un correo.'}, status=400)

    try:
        forms.EmailField().clean(email)
    except Exception:
        return JsonResponse({'ok': False, 'error': 'El correo no es válido.'}, status=400)

    if User.objects.filter(email__iexact=email).exists():
        return JsonResponse({'ok': False, 'error': 'Ese correo ya está registrado.'}, status=400)

    generar_y_enviar_codigo_email(email)
    return JsonResponse({'ok': True, 'mensaje': 'Te enviamos un código a tu correo.'})


@require_POST
def ajax_verificar_codigo_email(request):
    email = request.POST.get('email', '').strip().lower()
    codigo = request.POST.get('codigo', '').strip()

    registro = CodigoVerificacionEmail.objects.filter(email__iexact=email).first()

    if not registro:
        return JsonResponse({'ok': False, 'error': 'Primero solicita el código para este correo.'}, status=400)

    if registro.expirado():
        return JsonResponse({'ok': False, 'error': 'El código expiró. Solicita uno nuevo.'}, status=400)

    registro.intentos += 1
    registro.save(update_fields=['intentos'])

    if registro.intentos > 5:
        return JsonResponse({'ok': False, 'error': 'Demasiados intentos. Solicita un código nuevo.'}, status=400)

    if registro.codigo != codigo:
        return JsonResponse({'ok': False, 'error': 'Código incorrecto.'}, status=400)

    registro.verificado = True
    registro.save(update_fields=['verificado'])
    return JsonResponse({'ok': True, 'mensaje': 'Correo verificado correctamente.'})

# === MIXIN BASE: SOLO ADMINISTRADOR ===
class MixinAdmin(LoginRequiredMixin, GroupRequiredMixin):
    group_required = ['Administrador']
    group_redirect_url = '/'
    group_error_message = 'Solo administradores pueden acceder a esta sección.'


# === AUTENTICACIÓN ===
class VistaRegistro(CreateView):
    form_class = FormularioRegistro
    template_name = 'security/registro.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        # La cuenta queda inactiva hasta que verifique el código por correo
        self.object.is_active = False
        self.object.save()
        generar_y_enviar_codigo(self.object)
        self.request.session['uid_pendiente'] = self.object.pk
        return response

    def get_success_url(self):
        return reverse_lazy('security:verificar_cuenta')


class VistaVerificarCuenta(View):
    template_name = 'security/verificar_codigo.html'

    def get(self, request):
        if not request.session.get('uid_pendiente'):
            return redirect('security:registro')
        return render(request, self.template_name)

    def post(self, request):
        uid = request.session.get('uid_pendiente')
        if not uid:
            return redirect('security:registro')

        user = get_object_or_404(User, pk=uid)
        codigo_ingresado = request.POST.get('codigo', '').strip()
        verificacion = getattr(user, 'verificacion', None)

        if verificacion and verificacion.expirado():
            messages.error(request, 'El código expiró. Te enviamos uno nuevo.')
            generar_y_enviar_codigo(user)
        elif verificacion and verificacion.codigo == codigo_ingresado:
            user.is_active = True
            user.save()
            verificacion.verificado = True
            verificacion.save()
            del request.session['uid_pendiente']
            login(request, user)
            messages.success(request, '¡Cuenta verificada! Bienvenido.')
            return redirect('billing:inicio')
        else:
            messages.error(request, 'Código incorrecto. Intenta de nuevo.')

        return render(request, self.template_name)


class VistaReenviarCodigo(View):
    def get(self, request):
        uid = request.session.get('uid_pendiente')
        if uid:
            user = get_object_or_404(User, pk=uid)
            generar_y_enviar_codigo(user)
            messages.info(request, 'Te enviamos un nuevo código a tu correo.')
        return redirect('security:verificar_cuenta')


class VistaLogin(LoginView):
    template_name = 'registration/login.html'


class VistaLogout(LogoutView):
    pass


# === USUARIOS (solo Administrador) ===
class ListaUsuarios(MixinAdmin, ListView):
    model = User
    template_name = 'security/lista_usuarios.html'
    context_object_name = 'items'


class EditarUsuario(MixinAdmin, UpdateView):
    model = User
    form_class = FormularioEditarUsuario
    template_name = 'security/formulario_usuario.html'
    success_url = reverse_lazy('security:lista_usuarios')


class EliminarUsuario(MixinAdmin, DeleteView):
    model = User
    template_name = 'security/confirmar_eliminar.html'
    success_url = reverse_lazy('security:lista_usuarios')


# === ROLES (solo Administrador) ===
class ListaRoles(MixinAdmin, ListView):
    model = Group
    template_name = 'security/lista_roles.html'
    context_object_name = 'items'


class CrearRol(MixinAdmin, CreateView):
    model = Group
    form_class = FormularioRol
    template_name = 'security/formulario_rol.html'
    success_url = reverse_lazy('security:lista_roles')


class EditarRol(MixinAdmin, UpdateView):
    model = Group
    form_class = FormularioRol
    template_name = 'security/formulario_rol.html'
    success_url = reverse_lazy('security:lista_roles')


class EliminarRol(MixinAdmin, DeleteView):
    model = Group
    template_name = 'security/confirmar_eliminar.html'
    success_url = reverse_lazy('security:lista_roles')


# === PERMISOS (solo Administrador) ===
class ListaPermisos(MixinAdmin, ListView):
    model = Permission
    template_name = 'security/lista_permisos.html'
    context_object_name = 'items'
    queryset = Permission.objects.select_related('content_type')


class CrearPermiso(MixinAdmin, CreateView):
    model = Permission
    fields = ['name', 'codename', 'content_type']
    template_name = 'security/formulario_permiso.html'
    success_url = reverse_lazy('security:lista_permisos')


class EditarPermiso(MixinAdmin, UpdateView):
    model = Permission
    fields = ['name', 'codename', 'content_type']
    template_name = 'security/formulario_permiso.html'
    success_url = reverse_lazy('security:lista_permisos')


class EliminarPermiso(MixinAdmin, DeleteView):
    model = Permission
    template_name = 'security/confirmar_eliminar.html'
    success_url = reverse_lazy('security:lista_permisos')


# Create your views here.
class CrearUsuario(MixinAdmin, CreateView):
    model = User
    template_name = 'security/formulario_usuario.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('security:lista_usuarios')

    from itertools import groupby


class MatrizPermisos(MixinAdmin, View):
    """
    Tabla cruzada: filas = permisos (agrupados por módulo), columnas = roles.
    Cada checkbox indica si ese rol tiene ese permiso.
    """
    template_name = 'security/matriz_permisos.html'

    def _construir_contexto(self):
        ACCIONES_ES = {
            'add': 'Agregar',
            'change': 'Editar',
            'delete': 'Eliminar',
            'view': 'Ver',
        }

        roles = list(Group.objects.order_by('name'))
        permisos = list(
            Permission.objects.select_related('content_type')
            .order_by('content_type__model', 'name')
        )

        # ids de permisos que cada rol ya tiene, para marcar los checkboxes
        permisos_por_rol = {
            rol.id: set(rol.permissions.values_list('id', flat=True))
            for rol in roles
        }

        # traducir cada permiso: "Agregar Cliente" en vez de "Can add cliente"
        for permiso in permisos:
            modelo_class = permiso.content_type.model_class()
            nombre_modelo = (
                modelo_class._meta.verbose_name.capitalize()
                if modelo_class else permiso.content_type.model
            )
            accion = permiso.codename.split('_')[0]
            permiso.nombre_es = f"{ACCIONES_ES.get(accion, accion)} {nombre_modelo}"

        # agrupar permisos por modelo (content_type) para mostrarlos en bloques
        grupos = []
        for modelo, perms_iter in groupby(permisos, key=lambda p: p.content_type.model):
            perms_list = list(perms_iter)
            modelo_class = perms_list[0].content_type.model_class()
            titulo = (
                modelo_class._meta.verbose_name_plural.upper()
                if modelo_class else modelo.upper()
            )
            grupos.append({'modelo': titulo, 'permisos': perms_list})

        return {
            'roles': roles,
            'grupos': grupos,
            'permisos_por_rol': permisos_por_rol,
        }

    def get(self, request):
        return render(request, self.template_name, self._construir_contexto())

    def post(self, request):
        roles = Group.objects.all()
        for rol in roles:
            ids_marcados = [
                int(pid) for pid in request.POST.getlist(f'rol_{rol.id}')
            ]
            rol.permissions.set(ids_marcados)

        messages.success(request, 'Permisos actualizados correctamente.')
        return redirect('security:matriz_permisos')

    


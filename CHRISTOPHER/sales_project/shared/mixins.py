from django.contrib import messages
from django.shortcuts import redirect


class StaffRequiredMixin:
    url_redireccion_staff = '/'
    mensaje_error_staff = 'No tienes permiso para realizar esta acción. Se requiere acceso de staff.'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, self.mensaje_error_staff)
            return redirect(self.url_redireccion_staff)
        return super().dispatch(request, *args, **kwargs)
    
class GroupRequiredMixin:
    """Verifica si el usuario pertenece a alguno de los roles indicados."""
    group_required = []
    group_redirect_url = '/'
    group_error_message = 'No tienes permiso para acceder a esta opción.'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)

        if request.user.groups.filter(name__in=self.group_required).exists():
            return super().dispatch(request, *args, **kwargs)

        messages.error(request, self.group_error_message)
        return redirect(self.group_redirect_url)
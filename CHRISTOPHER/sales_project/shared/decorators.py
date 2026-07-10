import logging
from functools import wraps
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import redirect

logger = logging.getLogger('auditoria')


def audit_action(nombre_accion):
    def decorator(vista_func):
        @wraps(vista_func)
        def wrapper(request, *args, **kwargs):
            usuario = request.user.username if request.user.is_authenticated else 'Anónimo'
            ip = request.META.get('REMOTE_ADDR', 'desconocida')
            metodo = request.method
            timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            ruta = request.path

            logger.info(
                f'[AUDITORIA] {timestamp} | Usuario: {usuario} | '
                f'Acción: {nombre_accion} | Método: {metodo} | '
                f'Ruta: {ruta} | IP: {ip}'
            )

            print(
                f'\n[AUDITORIA] {timestamp} | Usuario: {usuario} | '
                f'Acción: {nombre_accion} | Método: {metodo} | '
                f'Ruta: {ruta} | IP: {ip}'
            )

            response = vista_func(request, *args, **kwargs)

            if metodo == 'POST':
                print(f'[AUDITORIA] {timestamp} | COMPLETADO: {nombre_accion} por {usuario}')

            return response
        return wrapper
    return decorator


# ===== LO NUEVO QUE AGREGAS =====

def group_required(*nombres_grupos):
    def decorator(vista_func):
        @wraps(vista_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.is_superuser:
                return vista_func(request, *args, **kwargs)
            if user.groups.filter(name__in=nombres_grupos).exists():
                return vista_func(request, *args, **kwargs)
            messages.error(request, f'Requiere rol: {", ".join(nombres_grupos)}')
            return redirect('/')
        return wrapper
    return decorator


def catalog_action(nombre_accion):
    def decorator(vista_func):
        @wraps(vista_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not user.is_superuser and not user.groups.filter(
                name__in=['Analista de Compras', 'Administrador']
            ).exists():
                messages.error(request, 'No tienes permiso para acceder al catálogo.')
                return redirect('/')

            usuario = user.username if user.is_authenticated else 'Anónimo'
            ip = request.META.get('REMOTE_ADDR', 'desconocida')
            metodo = request.method
            timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            ruta = request.path

            print(f'\n[AUDITORIA] {timestamp} | Usuario: {usuario} | '
                  f'Acción: {nombre_accion} | Método: {metodo} | Ruta: {ruta} | IP: {ip}')

            response = vista_func(request, *args, **kwargs)

            if metodo == 'POST':
                print(f'[AUDITORIA] {timestamp} | COMPLETADO: {nombre_accion} por {usuario}')

            return response
        return wrapper
    return decorator


def sales_action(nombre_accion):
    def decorator(vista_func):
        @wraps(vista_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not user.is_superuser and not user.groups.filter(
                name__in=['Vendedor', 'Administrador']
            ).exists():
                messages.error(request, 'No tienes permiso para acceder a ventas.')
                return redirect('/')

            usuario = user.username if user.is_authenticated else 'Anónimo'
            ip = request.META.get('REMOTE_ADDR', 'desconocida')
            metodo = request.method
            timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            ruta = request.path

            print(f'\n[AUDITORIA] {timestamp} | Usuario: {usuario} | '
                  f'Acción: {nombre_accion} | Método: {metodo} | Ruta: {ruta} | IP: {ip}')

            response = vista_func(request, *args, **kwargs)

            if metodo == 'POST':
                print(f'[AUDITORIA] {timestamp} | COMPLETADO: {nombre_accion} por {usuario}')

            return response
        return wrapper
    return decorator

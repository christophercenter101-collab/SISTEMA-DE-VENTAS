from django.db import models

# Create your models here.
import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import models
from django.utils import timezone


class CodigoVerificacion(models.Model):
    """Guarda el código de 6 dígitos enviado por correo al crear la cuenta."""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='verificacion')
    codigo = models.CharField(max_length=6)
    creado_en = models.DateTimeField(auto_now_add=True)
    verificado = models.BooleanField(default=False)

    def expirado(self):
        return timezone.now() > self.creado_en + timedelta(minutes=15)


def generar_y_enviar_codigo(user):
    """Crea un código nuevo para el usuario y lo envía por correo."""
    codigo = f"{random.randint(0, 999999):06d}"
    CodigoVerificacion.objects.update_or_create(
        usuario=user,
        defaults={'codigo': codigo, 'verificado': False, 'creado_en': timezone.now()},
    )
    send_mail(
        subject='Tu código de verificación - Sistema de Ventas',
        message=(
            f'Hola {user.first_name or user.username},\n\n'
            f'Tu código de verificación es: {codigo}\n\n'
            f'Vence en 15 minutos. Si no creaste esta cuenta, ignora este mensaje.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
class CodigoVerificacionEmail(models.Model):
    """
    Código de 6 dígitos para verificar un correo ANTES de que exista el
    usuario (se usa en el formulario de registro, junto al campo Email).
    """
    email = models.EmailField(unique=True)
    codigo = models.CharField(max_length=6)
    creado_en = models.DateTimeField(auto_now_add=True)
    verificado = models.BooleanField(default=False)
    intentos = models.PositiveSmallIntegerField(default=0)

    def expirado(self):
        return timezone.now() > self.creado_en + timedelta(minutes=15)

    def __str__(self):
        return f'{self.email} ({"verificado" if self.verificado else "pendiente"})'


def generar_y_enviar_codigo_email(email):
    """Crea/renueva el código para un correo (aún sin usuario) y lo envía."""
    codigo = f"{random.randint(0, 999999):06d}"
    registro, _ = CodigoVerificacionEmail.objects.update_or_create(
        email=email,
        defaults={'codigo': codigo, 'verificado': False, 'creado_en': timezone.now(), 'intentos': 0},
    )
    send_mail(
        subject='Tu código de verificación - Sistema de Ventas',
        message=(
            f'Hola,\n\n'
            f'Tu código de verificación es: {codigo}\n\n'
            f'Ingresa este código en la página de registro para confirmar tu correo. '
            f'Vence en 15 minutos. Si no solicitaste esto, ignora este mensaje.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )
    return registro
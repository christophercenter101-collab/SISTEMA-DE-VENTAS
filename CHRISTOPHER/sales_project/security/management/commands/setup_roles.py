from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

ROLES = {
    'Administrador': '__all__',
    'Vendedor': [
        'view_cliente', 'add_cliente', 'change_cliente',
        'view_perfilcliente', 'add_perfilcliente', 'change_perfilcliente',
        'view_factura', 'add_factura', 'change_factura',
        'view_detallefactura', 'add_detallefactura', 'change_detallefactura',
        'view_producto',
    ],
    'Analista de Compras': [
        'view_marca', 'add_marca', 'change_marca', 'delete_marca',
        'view_grupoproducto', 'add_grupoproducto', 'change_grupoproducto', 'delete_grupoproducto',
        'view_proveedor', 'add_proveedor', 'change_proveedor', 'delete_proveedor',
        'view_producto', 'add_producto', 'change_producto', 'delete_producto',
    ],
}


class Command(BaseCommand):
    help = 'Crea los 3 roles del sistema con sus permisos'

    def handle(self, *args, **kwargs):
        for role_name, codenames in ROLES.items():
            group, created = Group.objects.get_or_create(name=role_name)

            if codenames == '__all__':
                perms = Permission.objects.all()
            else:
                perms = Permission.objects.filter(codename__in=codenames)

            group.permissions.set(perms)

            status = 'creado' if created else 'actualizado'
            self.stdout.write(self.style.SUCCESS(
                f'Rol "{role_name}" {status} con {perms.count()} permisos'
            ))
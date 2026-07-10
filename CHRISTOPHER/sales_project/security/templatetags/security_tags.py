from django import template

register = template.Library()


@register.filter(name='has_group')
def has_group(user, group_name):
    """
    Uso en template:
    {% load security_tags %}
    {% if user|has_group:'Vendedor' %} ... {% endif %}
    """
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name=group_name).exists()


@register.filter(name='get_item')
def get_item(diccionario, clave):
    """
    Uso en template:
    {{ mi_diccionario|get_item:mi_clave }}
    """
    return diccionario.get(clave, set())

@register.filter(name='codename_es')
def codename_es(codename):
    """
    Traduce el prefijo del codename al español, solo para mostrar en pantalla.
    add_cliente -> agregar_cliente
    Uso en template:
    {{ permiso.codename|codename_es }}
    """
    ACCIONES = {
        'add': 'agregar',
        'change': 'editar',
        'delete': 'eliminar',
        'view': 'ver',
    }
    partes = codename.split('_', 1)
    if len(partes) != 2:
        return codename
    accion, resto = partes
    return f"{ACCIONES.get(accion, accion)}_{resto}"
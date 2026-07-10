from decimal import Decimal
from .models import Producto

CARRITO_SESSION_ID = 'carrito'


class Carrito:
    """Carrito de compras basado en la sesión del usuario."""

    def __init__(self, request):
        self.session = request.session
        carrito = self.session.get(CARRITO_SESSION_ID)
        if not carrito:
            carrito = self.session[CARRITO_SESSION_ID] = {}
        self.carrito = carrito

    def agregar(self, producto, cantidad=1):
        producto_id = str(producto.id)
        if producto_id not in self.carrito:
            self.carrito[producto_id] = {
                'cantidad': 0,
                'precio_unitario': str(producto.precio_unitario),
            }
        nueva_cantidad = self.carrito[producto_id]['cantidad'] + cantidad
        # No permitir agregar más unidades de las que hay en stock
        self.carrito[producto_id]['cantidad'] = max(1, min(nueva_cantidad, producto.stock))
        self.guardar()

    def actualizar_cantidad(self, producto_id, cantidad):
        producto_id = str(producto_id)
        if producto_id in self.carrito and cantidad > 0:
            self.carrito[producto_id]['cantidad'] = cantidad
            self.guardar()

    def eliminar(self, producto_id):
        producto_id = str(producto_id)
        if producto_id in self.carrito:
            del self.carrito[producto_id]
            self.guardar()

    def vaciar(self):
        self.session[CARRITO_SESSION_ID] = {}
        self.guardar()

    def guardar(self):
        self.session.modified = True

    def __iter__(self):
        ids_productos = self.carrito.keys()
        productos = Producto.objects.filter(id__in=ids_productos)
        productos_por_id = {str(p.id): p for p in productos}

        for producto_id, datos in self.carrito.items():
            producto = productos_por_id.get(producto_id)
            if not producto:
                continue
            precio_unitario = Decimal(datos['precio_unitario'])
            cantidad = datos['cantidad']
            yield {
                'producto': producto,
                'cantidad': cantidad,
                'precio_unitario': precio_unitario,
                'subtotal': precio_unitario * cantidad,
            }

    def __len__(self):
        return sum(item['cantidad'] for item in self.carrito.values())

    def total(self):
        return sum(
            Decimal(item['precio_unitario']) * item['cantidad']
            for item in self.carrito.values()
        )

from django.db import models
from django.contrib.auth.models import User
from shared.validators import validate_cedula_ec


class Marca(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre de Marca')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha Actualización')

    class Meta:
        verbose_name = 'Marca'
        verbose_name_plural = 'Marcas'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class GrupoProducto(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre de Grupo')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha Actualización')

    class Meta:
        verbose_name = 'Grupo de Producto'
        verbose_name_plural = 'Grupos de Productos'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    nombre = models.CharField(max_length=200, verbose_name='Nombre Empresa')
    contacto = models.CharField(max_length=200, blank=True, null=True, verbose_name='Nombre Contacto')
    correo = models.EmailField(blank=True, null=True, verbose_name='Correo Electrónico')
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name='Teléfono')
    direccion = models.TextField(blank=True, null=True, verbose_name='Dirección')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha Actualización')

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=200, verbose_name='Nombre Producto')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción')
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True, verbose_name='Imagen Producto')
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT, related_name='productos', verbose_name='Marca')
    grupo = models.ForeignKey(GrupoProducto, on_delete=models.PROTECT, related_name='productos', verbose_name='Grupo')
    proveedores = models.ManyToManyField(Proveedor, related_name='productos', blank=True, verbose_name='Proveedores')
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Precio Unitario')
    stock = models.IntegerField(default=0, verbose_name='Stock')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha Actualización')

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['nombre']

    def __str__(self):
        if self.marca_id:
            return f'{self.nombre} ({self.marca.nombre})'
        return self.nombre


class Cliente(models.Model):
    cedula = models.CharField(max_length=13, unique=True, verbose_name='Cédula/RUC', validators=[validate_cedula_ec])
    nombres = models.CharField(max_length=100, verbose_name='Nombres')
    apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    correo = models.EmailField(blank=True, null=True, verbose_name='Correo Electrónico')
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name='Teléfono')
    direccion = models.TextField(blank=True, null=True, verbose_name='Dirección')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha Actualización')
    usuario = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='cliente', verbose_name='Usuario de la tienda'
    )
    cedula = models.CharField(max_length=13, unique=True, verbose_name='Cédula/RUC', validators=[validate_cedula_ec])
    
    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'

    def __str__(self):
        return f'{self.apellidos}, {self.nombres}'

    @property
    def nombre_completo(self):
        return f'{self.nombres} {self.apellidos}'


class PerfilCliente(models.Model):
    TIPO_CONTRIBUYENTE = [('final', 'Consumidor Final'), ('ruc', 'RUC'), ('rise', 'RISE')]
    PAGO = [('contado', 'Contado'), ('credito_15', '15 días'), ('credito_30', '30 días'), ('credito_60', '60 días')]

    cliente = models.OneToOneField(Cliente, on_delete=models.CASCADE, related_name='perfil', verbose_name='Cliente')
    tipo_contribuyente = models.CharField(max_length=10, choices=TIPO_CONTRIBUYENTE, default='final', verbose_name='Tipo Contribuyente')
    condicion_pago = models.CharField(max_length=15, choices=PAGO, default='contado', verbose_name='Condición de Pago')
    limite_credito = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Límite de Crédito')
    @property
    def credito_disponible(self):
        from django.db.models import Sum
        if not self.cliente.usuario_id:
            return self.limite_credito
        usado = self.cliente.usuario.pedidos.filter(
            metodo_pago='credito_cliente'
        ).exclude(estado='cancelado').aggregate(total=Sum('total'))['total'] or 0
        return self.limite_credito - usado
    notas = models.TextField(blank=True, null=True, verbose_name='Notas')

    class Meta:
        verbose_name = 'Perfil Cliente'
        verbose_name_plural = 'Perfiles Clientes'

    def __str__(self):
        return f'Perfil: {self.cliente}'


class Factura(models.Model):
    TIPO_PAGO = [
        ('contado', 'Contado'),
        ('credito', 'Crédito'),
    ]
    ESTADOS_FACTURA = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='facturas', verbose_name='Cliente')
    fecha_factura = models.DateTimeField(auto_now_add=True, verbose_name='Fecha Factura')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal')
    iva = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='IVA')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total')
    tipo_pago = models.CharField(max_length=10, choices=TIPO_PAGO, default='contado', verbose_name='Tipo de Pago')
    saldo = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Saldo Pendiente')
    estado = models.CharField(max_length=10, choices=ESTADOS_FACTURA, default='PAGADA', verbose_name='Estado')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        ordering = ['-fecha_factura']
        verbose_name = 'Factura'
        verbose_name_plural = 'Facturas'

    def __str__(self):
        return f'Factura #{self.id} - {self.cliente}'

    def actualizar_estado_pago(self):
        """Todas las facturas nuevas quedan con saldo pendiente hasta que se pague."""
        self.saldo = self.total
        self.estado = 'PENDIENTE' if self.total > 0 else 'PAGADA'


class DetalleFactura(models.Model):
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name='detalles', verbose_name='Factura')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='detalles_factura', verbose_name='Producto')
    cantidad = models.IntegerField(default=1, verbose_name='Cantidad')
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Precio Unitario')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal')

    class Meta:
        verbose_name = 'Detalle Factura'
        verbose_name_plural = 'Detalles Facturas'

    def __str__(self):
        return f'{self.producto.nombre} x {self.cantidad}'

    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)


class CuentaBancaria(models.Model):
    """Cuenta bancaria que se muestra al cliente para pagos por transferencia."""
    BANCOS = [
        ('guayaquil', 'Banco de Guayaquil'),
        ('pichincha', 'Banco Pichincha'),
        ('pacifico', 'Banco del Pacífico'),
    ]
    TIPOS_CUENTA = [
        ('ahorros', 'Cuenta de Ahorros'),
        ('corriente', 'Cuenta Corriente'),
    ]

    banco = models.CharField(max_length=20, choices=BANCOS, unique=True, verbose_name='Banco')
    titular = models.CharField(max_length=150, verbose_name='Nombre del Titular')
    identificacion = models.CharField(max_length=20, verbose_name='Cédula / RUC')
    tipo_cuenta = models.CharField(max_length=10, choices=TIPOS_CUENTA, default='ahorros', verbose_name='Tipo de Cuenta')
    numero_cuenta = models.CharField(max_length=30, verbose_name='Número de Cuenta')
    correo_confirmacion = models.EmailField(blank=True, verbose_name='Correo para enviar comprobante')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Cuenta Bancaria'
        verbose_name_plural = 'Cuentas Bancarias'

    def __str__(self):
        return f'{self.get_banco_display()} - {self.numero_cuenta}'


class Pedido(models.Model):
    """Pedido de compra realizado por un cliente desde la tienda en línea."""
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('cancelado', 'Cancelado'),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pedidos', verbose_name='Usuario')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Pedido')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='pendiente', verbose_name='Estado')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total')
    METODOS_PAGO = [
        ('paypal', 'PayPal'),
        ('guayaquil', 'Banco de Guayaquil'),
        ('pichincha', 'Banco Pichincha'),
        ('pacifico', 'Banco del Pacífico'),
        ('tarjeta_ficticia', 'Tarjeta de Crédito (Ficticia)'),
        ('credito_cliente', 'Crédito del Cliente'),
    ]
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO, default='paypal', verbose_name='Método de Pago')
    paypal_order_id = models.CharField(max_length=100, blank=True, null=True, verbose_name='ID de Orden PayPal')
    paypal_payer_email = models.EmailField(blank=True, null=True, verbose_name='Correo del Pagador (PayPal)')
    fecha_pago = models.DateTimeField(blank=True, null=True, verbose_name='Fecha de Pago')

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'

    def __str__(self):
        return f'Pedido #{self.id} - {self.usuario}'


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='items', verbose_name='Pedido')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='items_pedido', verbose_name='Producto')
    cantidad = models.PositiveIntegerField(default=1, verbose_name='Cantidad')
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Precio Unitario')

    class Meta:
        verbose_name = 'Item de Pedido'
        verbose_name_plural = 'Items de Pedido'

    def __str__(self):
        return f'{self.producto.nombre} x {self.cantidad}'

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

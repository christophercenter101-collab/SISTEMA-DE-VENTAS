from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth import login
from django.http import FileResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import json
from security.models import CodigoVerificacionEmail
from .models import *
from .forms import FormularioRegistro, FormularioMarca, FormularioFactura, FormularioDetalleFactura, FormularioProducto
from .pdf_excel import generar_pdf_factura, generar_excel_factura
from .carrito import Carrito
from shared.mixins import StaffRequiredMixin, GroupRequiredMixin
from shared.decorators import audit_action


# ========== MIXINS POR ROL ==========

class MixinCatalogo(LoginRequiredMixin, GroupRequiredMixin):
    """Solo Analista de Compras y Administrador pueden gestionar catálogo"""
    group_required = ['Analista de Compras', 'Administrador']
    group_redirect_url = '/'
    group_error_message = 'No tienes permiso para acceder al catálogo de compras.'


class MixinVentas(LoginRequiredMixin, GroupRequiredMixin):
    """Solo Vendedor y Administrador pueden gestionar ventas"""
    group_required = ['Vendedor', 'Administrador']
    group_redirect_url = '/'
    group_error_message = 'No tienes permiso para acceder a ventas.'


class MixinAdmin(LoginRequiredMixin, GroupRequiredMixin):
    """Solo Administrador puede gestionar seguridad"""
    group_required = ['Administrador']
    group_redirect_url = '/'
    group_error_message = 'Solo administradores pueden acceder a esta sección.'


class MixinPagos(LoginRequiredMixin, GroupRequiredMixin):
    """Administrador y Vendedor pueden gestionar los métodos/cuentas de pago"""
    group_required = ['Administrador', 'Vendedor']
    group_redirect_url = '/'
    group_error_message = 'No tienes permiso para gestionar los métodos de pago.'


# ========== INICIO ==========

@login_required
def inicio(request):
    """Vista principal adaptada según el rol del usuario."""
    user = request.user
    
    context = {
        'facturas_recientes': Factura.objects.all()[:5],
        'stock_bajo': Producto.objects.filter(stock__lte=5, activo=True),
    }
    
    # Administrador / Superuser: todo
    if user.is_superuser or user.groups.filter(name='Administrador').exists():
        context.update({
            'total_marcas': Marca.objects.count(),
            'total_productos': Producto.objects.count(),
            'total_clientes': Cliente.objects.count(),
            'total_facturas': Factura.objects.count(),
            'total_proveedores': Proveedor.objects.count(),
        })
    # Vendedor: solo clientes y facturas
    elif user.groups.filter(name='Vendedor').exists():
        context.update({
            'total_clientes': Cliente.objects.count(),
            'total_facturas': Factura.objects.count(),
        })
    # Analista de Compras: solo catálogo
    elif user.groups.filter(name='Analista de Compras').exists():
        context.update({
            'total_marcas': Marca.objects.count(),
            'total_productos': Producto.objects.count(),
            'total_proveedores': Proveedor.objects.count(),
        })
    else:
        # Sin rol asignado
        context.update({
            'total_marcas': 0, 'total_productos': 0,
            'total_clientes': 0, 'total_facturas': 0,
            'total_proveedores': 0,
        })
    
    return render(request, 'billing/inicio.html', context)


# ========== REGISTRO ==========

class VistaRegistro(CreateView):
    form_class = FormularioRegistro
    template_name = 'registration/registro.html'
    success_url = reverse_lazy('billing:inicio')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        CodigoVerificacionEmail.objects.filter(email__iexact=self.object.email).delete()
        return response
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        email_enviado = self.request.POST.get('email', '').strip().lower()
        if email_enviado:
            registro = CodigoVerificacionEmail.objects.filter(
                email__iexact=email_enviado, verificado=True
            ).first()
            if registro and not registro.expirado():
                context['email_ya_verificado'] = email_enviado
        return context


# ========== MARCA (Catálogo - FBV) ==========

@login_required
@audit_action('LISTAR_MARCAS')
def lista_marcas(request):
    marcas = Marca.objects.all()
    return render(request, 'billing/lista_marcas.html', {'marcas': marcas})

@login_required
@audit_action('CREAR_MARCA')
def crear_marca(request):
    if request.method == 'POST':
        form = FormularioMarca(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Marca creada exitosamente!')
            return redirect('billing:lista_marcas')
    else:
        form = FormularioMarca()
    return render(request, 'billing/formulario_marca.html', {'form': form, 'titulo': 'Crear Marca'})

@login_required
@audit_action('ACTUALIZAR_MARCA')
def editar_marca(request, pk):
    marca = get_object_or_404(Marca, pk=pk)
    if request.method == 'POST':
        form = FormularioMarca(request.POST, instance=marca)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Marca actualizada exitosamente!')
            return redirect('billing:lista_marcas')
    else:
        form = FormularioMarca(instance=marca)
    return render(request, 'billing/formulario_marca.html', {'form': form, 'titulo': 'Editar Marca'})

@login_required
@audit_action('ELIMINAR_MARCA')
def eliminar_marca(request, pk):
    marca = get_object_or_404(Marca, pk=pk)
    if request.method == 'POST':
        marca.delete()
        messages.success(request, '¡Marca eliminada exitosamente!')
        return redirect('billing:lista_marcas')
    return render(request, 'billing/confirmar_eliminar_marca.html', {'objeto': marca})


# ========== GRUPOPRODUCTO (Catálogo - CBV) ==========

class ListaGruposProducto(MixinCatalogo, ListView):
    model = GrupoProducto
    template_name = 'billing/lista_grupos.html'
    context_object_name = 'items'

class CrearGrupoProducto(MixinCatalogo, CreateView):
    model = GrupoProducto
    fields = ['nombre', 'activo']
    template_name = 'billing/formulario_grupo.html'
    success_url = reverse_lazy('billing:lista_grupos')

class EditarGrupoProducto(MixinCatalogo, UpdateView):
    model = GrupoProducto
    fields = ['nombre', 'activo']
    template_name = 'billing/formulario_grupo.html'
    success_url = reverse_lazy('billing:lista_grupos')

class EliminarGrupoProducto(MixinCatalogo, StaffRequiredMixin, DeleteView):
    model = GrupoProducto
    template_name = 'billing/confirmar_eliminar_grupo.html'
    success_url = reverse_lazy('billing:lista_grupos')
    staff_redirect_url = '/grupos/'


# ========== PROVEEDOR (Catálogo - CBV) ==========

class ListaProveedores(MixinCatalogo, ListView):
    model = Proveedor
    template_name = 'billing/lista_proveedores.html'
    context_object_name = 'items'

class CrearProveedor(MixinCatalogo, CreateView):
    model = Proveedor
    fields = ['nombre', 'contacto', 'correo', 'telefono', 'direccion', 'activo']
    template_name = 'billing/formulario_proveedor.html'
    success_url = reverse_lazy('billing:lista_proveedores')

class EditarProveedor(MixinCatalogo, UpdateView):
    model = Proveedor
    fields = ['nombre', 'contacto', 'correo', 'telefono', 'direccion', 'activo']
    template_name = 'billing/formulario_proveedor.html'
    success_url = reverse_lazy('billing:lista_proveedores')

class EliminarProveedor(MixinCatalogo, StaffRequiredMixin, DeleteView):
    model = Proveedor
    template_name = 'billing/confirmar_eliminar_proveedor.html'
    success_url = reverse_lazy('billing:lista_proveedores')
    staff_redirect_url = '/proveedores/'


# ========== PRODUCTO (Catálogo - CBV) ==========

class ListaProductos(MixinCatalogo, ListView):
    model = Producto
    template_name = 'billing/lista_productos.html'
    context_object_name = 'items'

class CrearProducto(MixinCatalogo, CreateView):
    model = Producto
    form_class = FormularioProducto
    template_name = 'billing/formulario_producto.html'
    success_url = reverse_lazy('billing:lista_productos')

class EditarProducto(MixinCatalogo, UpdateView):
    model = Producto
    form_class = FormularioProducto
    template_name = 'billing/formulario_producto.html'
    success_url = reverse_lazy('billing:lista_productos')

class EliminarProducto(MixinCatalogo, StaffRequiredMixin, DeleteView):
    model = Producto
    template_name = 'billing/confirmar_eliminar_producto.html'
    success_url = reverse_lazy('billing:lista_productos')
    staff_redirect_url = '/productos/'


# ========== CLIENTE (Ventas - CBV) ==========

class ListaClientes(MixinVentas, ListView):
    model = Cliente
    template_name = 'billing/lista_clientes.html'
    context_object_name = 'items'

class CrearCliente(MixinVentas, CreateView):
    model = Cliente
    fields = ['usuario', 'cedula', 'nombres', 'apellidos', 'correo', 'telefono', 'direccion', 'activo']
    template_name = 'billing/formulario_cliente.html'
    success_url = reverse_lazy('billing:lista_clientes')

class EditarCliente(MixinVentas, UpdateView):
    model = Cliente
    fields = ['usuario', 'cedula', 'nombres', 'apellidos', 'correo', 'telefono', 'direccion', 'activo']
    template_name = 'billing/formulario_cliente.html'
    success_url = reverse_lazy('billing:lista_clientes')

class EliminarCliente(MixinVentas, StaffRequiredMixin, DeleteView):
    model = Cliente
    template_name = 'billing/confirmar_eliminar_cliente.html'
    success_url = reverse_lazy('billing:lista_clientes')
    staff_redirect_url = '/clientes/'


# ========== FACTURA (Ventas - FBV) ==========

@login_required
def lista_facturas(request):
    facturas = Factura.objects.select_related('cliente').all()
    return render(request, 'billing/lista_facturas.html', {'items': facturas})

@login_required
def crear_factura(request):
    if request.method == 'POST':
        form = FormularioFactura(request.POST)
        formset = FormularioDetalleFactura(request.POST)
        if form.is_valid() and formset.is_valid():
            factura = form.save(commit=False)
            factura.save()
            formset.instance = factura
            formset.save()

            subtotal = sum(d.subtotal for d in factura.detalles.all())
            factura.subtotal = subtotal
            factura.iva = subtotal * Decimal('0.15')
            factura.total = factura.subtotal + factura.iva
            factura.actualizar_estado_pago()
            factura.save()

            messages.success(request, f'¡Factura #{factura.id} creada! Total: ${factura.total}')
            return redirect('billing:lista_facturas')
    else:
        form = FormularioFactura()
        formset = FormularioDetalleFactura()

    productos = Producto.objects.filter(activo=True).values('id', 'nombre', 'precio_unitario')

    return render(request, 'billing/formulario_factura.html', {
        'form': form,
        'formset': formset,
        'titulo': 'Crear Factura',
        'productos': productos,
    })
@login_required
def detalle_factura(request, pk):
    factura = get_object_or_404(
        Factura.objects.select_related('cliente')
        .prefetch_related('detalles__producto'),
        pk=pk
    )
    return render(request, 'billing/detalle_factura.html', {'factura': factura})

@login_required
def eliminar_factura(request, pk):
    factura = get_object_or_404(Factura, pk=pk)
    if request.method == 'POST':
        factura_id = factura.id
        factura.delete()
        messages.success(request, f'¡Factura #{factura_id} eliminada!')
        return redirect('billing:lista_facturas')
    return render(request, 'billing/confirmar_eliminar_factura.html', {'objeto': factura})


# ========== CUENTAS BANCARIAS (Métodos de pago - CBV) ==========

class ListaCuentasBancarias(MixinPagos, ListView):
    model = CuentaBancaria
    template_name = 'billing/lista_cuentas_bancarias.html'
    context_object_name = 'items'

class CrearCuentaBancaria(MixinPagos, CreateView):
    model = CuentaBancaria
    fields = ['banco', 'titular', 'identificacion', 'tipo_cuenta', 'numero_cuenta', 'correo_confirmacion', 'activa']
    template_name = 'billing/formulario_cuenta_bancaria.html'
    success_url = reverse_lazy('billing:lista_cuentas_bancarias')

class EditarCuentaBancaria(MixinPagos, UpdateView):
    model = CuentaBancaria
    fields = ['banco', 'titular', 'identificacion', 'tipo_cuenta', 'numero_cuenta', 'correo_confirmacion', 'activa']
    template_name = 'billing/formulario_cuenta_bancaria.html'
    success_url = reverse_lazy('billing:lista_cuentas_bancarias')

class EliminarCuentaBancaria(MixinPagos, DeleteView):
    model = CuentaBancaria
    template_name = 'billing/confirmar_eliminar_cuenta_bancaria.html'
    success_url = reverse_lazy('billing:lista_cuentas_bancarias')


# ========== TIENDA (Compra en línea + Carrito + PayPal) ==========

@login_required
def tienda(request):
    """Catálogo público de productos disponibles para comprar."""
    productos = Producto.objects.filter(activo=True, stock__gt=0).select_related('marca', 'grupo')

    q = request.GET.get('q', '').strip()
    if q:
        productos = productos.filter(nombre__icontains=q)

    marca_id = request.GET.get('marca')
    if marca_id:
        productos = productos.filter(marca_id=marca_id)

    return render(request, 'billing/tienda.html', {
        'productos': productos,
        'marcas': Marca.objects.filter(activo=True),
        'q': q,
        'marca_id': marca_id,
        'carrito_cantidad': len(Carrito(request)),
    })


@login_required
@require_POST
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id, activo=True)

    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except (TypeError, ValueError):
        cantidad = 1
    cantidad = max(1, cantidad)

    if producto.stock < 1:
        messages.error(request, f'"{producto.nombre}" no tiene stock disponible.')
    else:
        carrito = Carrito(request)
        carrito.agregar(producto, cantidad)
        messages.success(request, f'"{producto.nombre}" se agregó al carrito.')

    return redirect(request.POST.get('next') or 'billing:tienda')


@login_required
def ver_carrito(request):
    carrito = Carrito(request)
    return render(request, 'billing/carrito.html', {'carrito': carrito})


@login_required
@require_POST
def actualizar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except (TypeError, ValueError):
        cantidad = 1
    cantidad = max(1, min(cantidad, producto.stock))

    carrito = Carrito(request)
    carrito.actualizar_cantidad(producto_id, cantidad)
    return redirect('billing:ver_carrito')


@login_required
def eliminar_del_carrito(request, producto_id):
    carrito = Carrito(request)
    carrito.eliminar(producto_id)
    messages.info(request, 'Producto eliminado del carrito.')
    return redirect('billing:ver_carrito')


@login_required
def checkout(request):
    carrito = Carrito(request)
    if len(carrito) == 0:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('billing:tienda')
    cliente = getattr(request.user, 'cliente', None)
    perfil = getattr(cliente, 'perfil', None) if cliente else None
        
    return render(request, 'billing/checkout.html', {
        'carrito': carrito,
        'paypal_client_id': settings.PAYPAL_CLIENT_ID,
        'paypal_currency': settings.PAYPAL_CURRENCY,
        'total_paypal': f'{carrito.total():.2f}',
        'cuentas_bancarias': CuentaBancaria.objects.filter(activa=True),
        'perfil_cliente': perfil,
    })
    


@login_required
@require_POST
def crear_pedido_transferencia(request, banco):
    """Crea un Pedido pendiente de pago por transferencia bancaria."""
    bancos_validos = dict(Pedido.METODOS_PAGO)
    if banco not in bancos_validos or banco == 'paypal':
        messages.error(request, 'Método de pago inválido.')
        return redirect('billing:checkout')

    carrito = Carrito(request)
    if len(carrito) == 0:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('billing:tienda')

    pedido = Pedido.objects.create(
        usuario=request.user,
        estado='pendiente',
        total=carrito.total(),
        metodo_pago=banco,
    )

    for item in carrito:
        ItemPedido.objects.create(
            pedido=pedido,
            producto=item['producto'],
            cantidad=item['cantidad'],
            precio_unitario=item['precio_unitario'],
        )
        # El stock se descuenta solo cuando un administrador confirma el pago
        # (revisando el comprobante), no al momento de crear el pedido.

    carrito.vaciar()
    messages.success(
        request,
        f'Tu pedido #{pedido.id} quedó registrado como pendiente. '
        f'Realiza la transferencia y espera la confirmación de tu pago.'
    )
    return redirect('billing:detalle_pedido', pk=pedido.id)
@login_required
@require_POST
def crear_pedido_tarjeta_ficticia(request):
    """Simula el pago con una tarjeta de crédito ficticia (no se conecta a ningún banco real)."""
    carrito = Carrito(request)
    if len(carrito) == 0:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('billing:tienda')

    numero = request.POST.get('numero_tarjeta', '').replace(' ', '')
    cvv = request.POST.get('cvv', '').strip()

    if not (numero.isdigit() and len(numero) == 16):
        messages.error(request, 'El número de tarjeta ficticia debe tener 16 dígitos.')
        return redirect('billing:checkout')
    if not (cvv.isdigit() and len(cvv) in (3, 4)):
        messages.error(request, 'El CVV ingresado no es válido.')
        return redirect('billing:checkout')

    pedido = Pedido.objects.create(
        usuario=request.user,
        estado='pagado',
        total=carrito.total(),
        metodo_pago='tarjeta_ficticia',
        fecha_pago=timezone.now(),
    )

    for item in carrito:
        producto = item['producto']
        ItemPedido.objects.create(
            pedido=pedido, producto=producto,
            cantidad=item['cantidad'], precio_unitario=item['precio_unitario'],
        )
        producto.stock = max(0, producto.stock - item['cantidad'])
        producto.save(update_fields=['stock'])

    carrito.vaciar()
    messages.success(request, f'Pago simulado exitoso. Tu pedido #{pedido.id} quedó registrado como pagado.')
    return redirect('billing:detalle_pedido', pk=pedido.id)


@login_required
@require_POST
def crear_pedido_credito_cliente(request):
    """Descuenta el pago del límite de crédito asignado al cliente."""
    carrito = Carrito(request)
    if len(carrito) == 0:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('billing:tienda')

    cliente = getattr(request.user, 'cliente', None)
    perfil = getattr(cliente, 'perfil', None) if cliente else None

    if not perfil:
        messages.error(request, 'Tu usuario no tiene un perfil de cliente con crédito asignado.')
        return redirect('billing:checkout')

    total = carrito.total()
    if total > perfil.credito_disponible:
        messages.error(
            request,
            f'No tienes crédito suficiente. Disponible: ${perfil.credito_disponible}, requerido: ${total}.'
        )
        return redirect('billing:checkout')

    pedido = Pedido.objects.create(
        usuario=request.user,
        estado='pagado',
        total=total,
        metodo_pago='credito_cliente',
        fecha_pago=timezone.now(),
    )

    for item in carrito:
        producto = item['producto']
        ItemPedido.objects.create(
            pedido=pedido, producto=producto,
            cantidad=item['cantidad'], precio_unitario=item['precio_unitario'],
        )
        producto.stock = max(0, producto.stock - item['cantidad'])
        producto.save(update_fields=['stock'])

    carrito.vaciar()
    messages.success(request, f'Tu pedido #{pedido.id} fue pagado con tu crédito.')
    return redirect('billing:detalle_pedido', pk=pedido.id)

@login_required
@require_POST
def procesar_pago_paypal(request):
    """
    Recibe la confirmación del pago desde el botón de PayPal (JS SDK) una vez
    que la orden fue capturada en el navegador, y registra el Pedido como pagado.
    """
    try:
        datos = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, TypeError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'Datos de pago inválidos.'}, status=400)

    carrito = Carrito(request)
    if len(carrito) == 0:
        return JsonResponse({'ok': False, 'error': 'El carrito está vacío.'}, status=400)

    pedido = Pedido.objects.create(
        usuario=request.user,
        estado='pagado',
        total=carrito.total(),
        metodo_pago='paypal',
        paypal_order_id=datos.get('orderID', ''),
        paypal_payer_email=datos.get('payer_email', ''),
        fecha_pago=timezone.now(),
    )

    for item in carrito:
        producto = item['producto']
        cantidad = item['cantidad']
        ItemPedido.objects.create(
            pedido=pedido,
            producto=producto,
            cantidad=cantidad,
            precio_unitario=item['precio_unitario'],
        )
        producto.stock = max(0, producto.stock - cantidad)
        producto.save(update_fields=['stock'])

    carrito.vaciar()

    return JsonResponse({'ok': True, 'pedido_id': pedido.id})


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(usuario=request.user).prefetch_related('items__producto')
    return render(request, 'billing/mis_pedidos.html', {'pedidos': pedidos})


@login_required
def detalle_pedido(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related('items__producto'),
        pk=pk, usuario=request.user,
    )
    return render(request, 'billing/detalle_pedido.html', {'pedido': pedido})


# ========== GESTIÓN DE PEDIDOS (Staff: confirmar pagos por transferencia) ==========

class GestionPedidos(MixinPagos, ListView):
    """Panel para Administrador/Vendedor: ver todos los pedidos y confirmar pagos por transferencia."""
    model = Pedido
    template_name = 'billing/gestion_pedidos.html'
    context_object_name = 'pedidos'
    queryset = Pedido.objects.select_related('usuario').prefetch_related('items__producto').all()


@login_required
@require_POST
def confirmar_pago_pedido(request, pk):
    """Marca un pedido como pagado (transferencia confirmada) y descuenta el stock."""
    if not (request.user.is_superuser
            or request.user.groups.filter(name__in=['Administrador', 'Vendedor']).exists()):
        messages.error(request, 'No tienes permiso para confirmar pagos.')
        return redirect('billing:inicio')

    pedido = get_object_or_404(Pedido.objects.prefetch_related('items__producto'), pk=pk)

    if pedido.estado == 'pagado':
        messages.info(request, f'El pedido #{pedido.id} ya estaba confirmado como pagado.')
        return redirect('billing:gestion_pedidos')

    for item in pedido.items.select_related('producto'):
        producto = item.producto
        producto.stock = max(0, producto.stock - item.cantidad)
        producto.save(update_fields=['stock'])

    pedido.estado = 'pagado'
    pedido.fecha_pago = timezone.now()
    pedido.save(update_fields=['estado', 'fecha_pago'])

    messages.success(request, f'Pedido #{pedido.id} confirmado como pagado. Stock actualizado.')
    return redirect('billing:gestion_pedidos')


# ========== API Y DESCARGAS ==========

@login_required
def api_precio_producto(request, producto_id):
    try:
        producto = Producto.objects.get(pk=producto_id)
        return JsonResponse({
            'precio': float(producto.precio_unitario),
            'nombre': producto.nombre
        })
    except Producto.DoesNotExist:
        return JsonResponse({'error': 'Producto no encontrado'}, status=404)

@login_required
def descargar_pdf(request, pk):
    buffer = generar_pdf_factura(pk)
    return FileResponse(buffer, as_attachment=True, filename=f'factura_{pk}.pdf')

@login_required
def descargar_excel(request, pk):
    buffer = generar_excel_factura(pk)
    return FileResponse(buffer, as_attachment=True, filename=f'factura_{pk}.xlsx')

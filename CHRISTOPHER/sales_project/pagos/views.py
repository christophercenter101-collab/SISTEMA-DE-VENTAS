from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from billing.models import Factura
from .models import PagoFactura
from .forms import FormularioPago


@login_required
def compras_pendientes(request):
    """Lista de facturas con saldo pendiente."""
    facturas = Factura.objects.filter(
        estado='PENDIENTE'
    ).select_related('cliente').order_by('-fecha_factura')
    return render(request, 'pagos/compras_pendientes.html', {'facturas': facturas})


@login_required
def registrar_pago(request, factura_id):
    factura = get_object_or_404(Factura, pk=factura_id)

    if factura.estado == 'PAGADA':
        messages.warning(request, 'Esta factura ya está cancelada, no requiere más pagos.')
        return redirect('pagos:compras_pendientes')

    if request.method == 'POST':
        form = FormularioPago(request.POST, factura=factura)
        if form.is_valid():
            with transaction.atomic():
                pago = form.save(commit=False)
                pago.factura = factura
                pago.save()

                factura.saldo = factura.saldo - pago.valor
                if factura.saldo <= 0:
                    factura.saldo = 0
                    factura.estado = 'PAGADA'
                else:
                    factura.estado = 'PENDIENTE'
                factura.save(update_fields=['saldo', 'estado'])

            messages.success(request, f'Abono de ${pago.valor} registrado. Saldo restante: ${factura.saldo}')
            return redirect('pagos:historial_pagos', factura_id=factura.id)
    else:
        form = FormularioPago(factura=factura)

    return render(request, 'pagos/registrar_pago.html', {
        'form': form,
        'factura': factura,
        'titulo': f'Registrar Pago - Factura #{factura.id}',
    })


@login_required
def historial_pagos(request, factura_id):
    factura = get_object_or_404(Factura, pk=factura_id)
    pagos = factura.pagos.all()
    return render(request, 'pagos/historial_pagos.html', {
        'factura': factura,
        'pagos': pagos,
    })


@login_required
def editar_pago(request, pk):
    pago = get_object_or_404(PagoFactura, pk=pk)
    factura = pago.factura

    if factura.estado == 'PAGADA' and pago.valor == factura.saldo:
        pass  # se recalcula abajo, no bloqueamos edición por estado aquí

    if request.method == 'POST':
        form = FormularioPago(request.POST, instance=pago, factura=factura)
        if form.is_valid():
            with transaction.atomic():
                valor_anterior = pago.valor
                pago_editado = form.save()

                # Revertir el valor anterior y aplicar el nuevo
                saldo_recalculado = factura.saldo + valor_anterior - pago_editado.valor
                factura.saldo = saldo_recalculado
                if factura.saldo <= 0:
                    factura.saldo = 0
                    factura.estado = 'PAGADA'
                else:
                    factura.estado = 'PENDIENTE'
                factura.save(update_fields=['saldo', 'estado'])

            messages.success(request, 'Pago actualizado correctamente.')
            return redirect('pagos:historial_pagos', factura_id=factura.id)
    else:
        form = FormularioPago(instance=pago, factura=factura)

    return render(request, 'pagos/registrar_pago.html', {
        'form': form,
        'factura': factura,
        'titulo': f'Editar Pago - Factura #{factura.id}',
    })


@login_required
def eliminar_pago(request, pk):
    pago = get_object_or_404(PagoFactura, pk=pk)
    factura = pago.factura

    if factura.estado == 'PAGADA':
        messages.error(request, 'No se puede eliminar un pago de una factura ya cancelada.')
        return redirect('pagos:historial_pagos', factura_id=factura.id)

    if request.method == 'POST':
        with transaction.atomic():
            valor = pago.valor
            pago.delete()

            factura.saldo = factura.saldo + valor
            factura.estado = 'PENDIENTE' if factura.saldo > 0 else 'PAGADA'
            factura.save(update_fields=['saldo', 'estado'])

        messages.success(request, 'Pago eliminado y saldo restaurado.')
        return redirect('pagos:historial_pagos', factura_id=factura.id)

    return render(request, 'pagos/confirmar_eliminar_pago.html', {'pago': pago})

from django.db import models
from billing.models import Factura


class PagoFactura(models.Model):
    factura = models.ForeignKey(
        Factura,
        on_delete=models.PROTECT,
        related_name='pagos'
    )
    fecha = models.DateField()
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    observacion = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_registro']
        verbose_name = 'Pago de Factura'
        verbose_name_plural = 'Pagos de Facturas'

    def __str__(self):
        return f'Abono ${self.valor} - Factura #{self.factura_id}'

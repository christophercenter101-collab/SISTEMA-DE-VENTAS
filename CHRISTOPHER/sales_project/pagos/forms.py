from django import forms
from decimal import Decimal
from .models import PagoFactura


class FormularioPago(forms.ModelForm):
    class Meta:
        model = PagoFactura
        fields = ['fecha', 'valor', 'observacion']
        widgets = {
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, factura=None, **kwargs):
        self.factura = factura
        super().__init__(*args, **kwargs)

    def clean_valor(self):
        valor = self.cleaned_data.get('valor')

        if valor is None or valor <= Decimal('0'):
            raise forms.ValidationError('El pago debe ser mayor a cero.')

        if self.factura:
            saldo_actual = self.factura.saldo
            # Si estamos editando un pago existente, se debe sumar de vuelta su valor original
            if self.instance and self.instance.pk:
                saldo_actual += self.instance.valor
            if valor > saldo_actual:
                raise forms.ValidationError(
                    f'El pago (${valor}) no puede ser mayor al saldo pendiente (${saldo_actual}).'
                )
        return valor
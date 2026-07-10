from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.forms import inlineformset_factory
from .models import Marca, Factura, DetalleFactura, Producto
from security.models import CodigoVerificacionEmail

class FormularioRegistro(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields:
            self.fields[f].widget.attrs['class'] = 'form-control'
def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        registro = CodigoVerificacionEmail.objects.filter(email__iexact=email).first()
        if not registro or not registro.verificado:
            raise forms.ValidationError(
                'Debes verificar este correo con el código antes de registrarte.'
            )
        if registro.expirado():
            raise forms.ValidationError(
                'La verificación de este correo expiró. Vuelve a solicitar el código.'
            )
        return email

class FormularioMarca(forms.ModelForm):
    class Meta:
        model = Marca
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class FormularioProducto(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'imagen', 'marca', 'grupo', 'proveedores', 'precio_unitario', 'stock', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'imagen': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'marca': forms.Select(attrs={'class': 'form-select'}),
            'grupo': forms.Select(attrs={'class': 'form-select'}),
            'proveedores': forms.SelectMultiple(attrs={'class': 'form-select'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class FormularioFactura(forms.ModelForm):
    class Meta:
        model = Factura
        fields = ['cliente', 'tipo_pago']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'tipo_pago': forms.Select(attrs={'class': 'form-select'}),
        }


# Formset SIN filas vacías (extra=0), el usuario agrega con JS
FormularioDetalleFactura = inlineformset_factory(
    Factura,
    DetalleFactura,
    fields=['producto', 'cantidad', 'precio_unitario'],
    extra=0,           # ← SIN filas vacías
    can_delete=False,  # ← Sin checkbox de eliminar
    widgets={
        'producto': forms.Select(attrs={'class': 'form-select producto-select'}),
        'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'value': 1}),
        'precio_unitario': forms.NumberInput(attrs={'class': 'form-control precio-unitario', 'step': '0.01', 'readonly': 'readonly'}),
    }
)

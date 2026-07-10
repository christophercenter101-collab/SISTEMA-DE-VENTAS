from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('billing', '0003_cuentabancaria_alter_pedido_metodo_pago'),
    ]

    operations = [
        migrations.AddField(
            model_name='cliente',
            name='usuario',
            field=models.OneToOneField(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name='cliente', to=settings.AUTH_USER_MODEL,
                verbose_name='Usuario de la tienda',
            ),
        ),
        migrations.AlterField(
            model_name='pedido',
            name='metodo_pago',
            field=models.CharField(
                choices=[('paypal', 'PayPal'), ('guayaquil', 'Banco de Guayaquil'),
                         ('pichincha', 'Banco Pichincha'), ('pacifico', 'Banco del Pacífico'),
                         ('tarjeta_ficticia', 'Tarjeta de Crédito (Ficticia)'),
                         ('credito_cliente', 'Crédito del Cliente')],
                default='paypal', max_length=20, verbose_name='Método de Pago',
            ),
        ),
    ]
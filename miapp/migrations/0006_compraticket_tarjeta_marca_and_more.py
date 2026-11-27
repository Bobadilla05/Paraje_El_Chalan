from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('miapp', '0005_compraticket_correo_enviado_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='compraticket',
            name='tarjeta_marca',
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name='compraticket',
            name='tarjeta_ultimos4',
            field=models.CharField(blank=True, max_length=4),
        ),
    ]

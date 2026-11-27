from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('miapp', '0004_tipoentrada_compraticket'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='compraticket',
            options={'ordering': ['-fecha_compra']},
        ),
        migrations.AddField(
            model_name='compraticket',
            name='correo_enviado',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='compraticket',
            name='fecha_envio_correo',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='compraticket',
            name='error_correo',
            field=models.TextField(blank=True),
        ),
    ]

# Configurar el envío de correos (Gmail)

Cada compra se guarda en la base de datos y se envía una confirmación al
correo que el visitante escribió. Para que Django pueda enviar correos
reales necesitas una cuenta de Gmail **remitente** con una *contraseña de aplicación*:

1. Entra a tu cuenta de Google → **Seguridad** → activa la **verificación en 2 pasos**.
2. En https://myaccount.google.com/apppasswords crea una contraseña de aplicación
   (te da 16 letras). No uses tu contraseña normal de Gmail.
3. Antes de iniciar el servidor, define las variables de entorno:

**Windows (PowerShell)**
```
$env:EMAIL_HOST_USER = "tu_correo@gmail.com"
$env:EMAIL_HOST_PASSWORD = "abcdefghijklmnop"
python manage.py runserver
```

**Windows (CMD)**
```
set EMAIL_HOST_USER=tu_correo@gmail.com
set EMAIL_HOST_PASSWORD=abcdefghijklmnop
python manage.py runserver
```

**Mac / Linux**
```
export EMAIL_HOST_USER="tu_correo@gmail.com"
export EMAIL_HOST_PASSWORD="abcdefghijklmnop"
python manage.py runserver
```

Si no defines las variables, el correo solo se imprime en la consola del servidor.

## Aplicar los cambios de base de datos

```
python manage.py migrate
```

(agrega a `CompraTicket` los campos `correo_enviado`, `fecha_envio_correo` y `error_correo`).
Puedes ver todas las compras y si su correo se envió desde `/admin/`.

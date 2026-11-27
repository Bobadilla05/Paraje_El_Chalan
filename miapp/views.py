import logging
import re
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone

from .models import Resena, TipoEntrada, CompraTicket

logger = logging.getLogger(__name__)

def misitio(request):
    return render(request, 'index.html')

def miPagina(request):
    return render(request, 'index.html')

def actividades(request):
    return render(request, 'sitios web/actividades.html')

def instalaciones(request):
    return render(request, 'sitios web/instalaciones.html')

def ubicacion(request):
    return render(request, 'sitios web/ubicacion.html')

def comentarios(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        visita = request.POST.get("visita", "").strip()
        estrellas = request.POST.get("estrellas", "")
        comentario = request.POST.get("comentario", "").strip()

        if not nombre or not comentario:
            messages.error(
                request, "Porfavor, escriba su nombre y su experiencia"
            )
            return redirect("comentarios")

        try:
            estrellas = int(estrellas)
        except (ValueError, TypeError):
            estrellas = 0

        if estrellas < 1 or estrellas > 5:
            messages.error(
                request, "Porfavor, seleccione una calificación entre 1 y 5 estrellas"
            )
            return redirect("comentarios")

        Resena.objects.create(
            nombre = nombre,
            visita = visita,
            estrellas = estrellas,
            comentario = comentario,
            usuario = request.user if request.user.is_authenticated else None
        )

        messages.success(request, "Gracias por dejar tu opinión")
        return redirect("comentarios")

    resenas = Resena.objects.order_by("-fecha_creacion")
    total_resenas = resenas.count()
    promedio = Resena.objects.aggregate(
        promedio = Avg("estrellas")
    )["promedio"] or 0

    promedio_estrellas = (
        "★" * round(promedio) + 
        "☆" * (5 - round(promedio))
    )

    return render(
        request,
        "sitios web/comentarios.html",
        {
            "resenas": resenas,
            "promedio": promedio,
            "total_resenas": total_resenas,
            "promedio_estrellas": promedio_estrellas
        }
    )


def enviar_correo_compra(compra):
    """Envía al correo registrado la notificación de compra y guarda
    en la base de datos si el envío fue exitoso o el error ocurrido."""
    contexto = {"compra": compra}
    texto = render_to_string("emails/confirmacion_compra.txt", contexto)
    html = render_to_string("emails/confirmacion_compra.html", contexto)

    mensaje = EmailMultiAlternatives(
        subject=f"Confirmación de compra · El Sundial · Folio {str(compra.folio)[:8].upper()}",
        body=texto,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[compra.correo],
    )
    mensaje.attach_alternative(html, "text/html")

    try:
        mensaje.send(fail_silently=False)
    except Exception as error:
        logger.exception("No se pudo enviar el correo de la compra %s", compra.folio)
        compra.correo_enviado = False
        compra.error_correo = str(error)[:1000]
    else:
        compra.correo_enviado = True
        compra.fecha_envio_correo = timezone.now()
        compra.error_correo = ""

    compra.save(update_fields=["correo_enviado", "fecha_envio_correo", "error_correo"])
    return compra.correo_enviado


# ---------------------------------------------------------------
#  Validación de tarjeta (pago simulado, sin pasarela real)
# ---------------------------------------------------------------
def pasa_luhn(numero):
    """Algoritmo de Luhn: detecta números de tarjeta mal escritos."""
    suma = 0
    for i, digito in enumerate(reversed(numero)):
        n = int(digito)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        suma += n
    return suma % 10 == 0


def detectar_marca(numero):
    if numero.startswith("4"):
        return "Visa"
    if re.match(r"^(5[1-5]|2[2-7])", numero):
        return "Mastercard"
    if re.match(r"^3[47]", numero):
        return "American Express"
    return "Tarjeta"


def validar_tarjeta(titular, numero_texto, vigencia_texto, cvv):
    """Devuelve (marca, ultimos4, error). Si error no es None, algo falló."""
    numero = re.sub(r"[\s-]", "", numero_texto)

    if not titular:
        return None, None, "Escribe el nombre que aparece en la tarjeta."
    if not numero.isdigit() or not 13 <= len(numero) <= 19 or not pasa_luhn(numero):
        return None, None, "El número de tarjeta no es válido."

    coincide = re.match(r"^(\d{2})\s*/\s*(\d{2})$", vigencia_texto)
    if not coincide:
        return None, None, "La vigencia debe tener el formato MM/AA."
    mes, anio = int(coincide.group(1)), 2000 + int(coincide.group(2))
    if not 1 <= mes <= 12:
        return None, None, "El mes de vigencia no es válido."
    hoy = timezone.localdate()
    if (anio, mes) < (hoy.year, hoy.month):
        return None, None, "La tarjeta está vencida."

    marca = detectar_marca(numero)
    largo_cvv = 4 if marca == "American Express" else 3
    if not cvv.isdigit() or len(cvv) != largo_cvv:
        return None, None, f"El CVV debe tener {largo_cvv} dígitos."

    return marca, numero[-4:], None


def comprar_entradas(request):
    tipo_entrada = TipoEntrada.objects.filter(activo=True).first()

    if tipo_entrada is None:
        messages.error(request, "Actualmente no hay entradas disponibles.")
        return redirect("misitio-home")

    if request.method == "POST":
        comprador = request.POST.get("comprador", "").strip()
        correo = request.POST.get("correo", "").strip()
        fecha_visita_texto = request.POST.get("fecha_visita", "")
        cantidad_texto = request.POST.get("cantidad", "")
        titular = request.POST.get("titular_tarjeta", "").strip()
        numero_tarjeta = request.POST.get("numero_tarjeta", "")
        vigencia = request.POST.get("vigencia_tarjeta", "").strip()
        cvv = request.POST.get("cvv_tarjeta", "").strip()

        if not comprador or not correo:
            messages.error(request, "Escribe tu nombre y correo electrónico.")
            return redirect("comprar_entradas")

        try:
            validate_email(correo)
        except ValidationError:
            messages.error(request, "El correo electrónico no es válido.")
            return redirect("comprar_entradas")

        try:
            fecha_visita = date.fromisoformat(fecha_visita_texto)
            cantidad = int(cantidad_texto)
        except (ValueError, TypeError):
            messages.error(request, "La fecha o la cantidad no son válidas.")
            return redirect("comprar_entradas")

        if fecha_visita < timezone.localdate():
            messages.error(request, "La fecha de visita no puede estar en el pasado.")
            return redirect("comprar_entradas")

        if cantidad < 1 or cantidad > 20:
            messages.error(request, "Puedes comprar entre 1 y 20 entradas.")
            return redirect("comprar_entradas")

        marca, ultimos4, error_tarjeta = validar_tarjeta(
            titular, numero_tarjeta, vigencia, cvv
        )
        if error_tarjeta:
            messages.error(request, error_tarjeta)
            return redirect("comprar_entradas")

        precio = tipo_entrada.precio
        total = precio * Decimal(cantidad)

        # 1) Se guarda la compra en la base de datos
        with transaction.atomic():
            compra = CompraTicket.objects.create(
                comprador=comprador,
                correo=correo,
                tipo_entrada=tipo_entrada,
                fecha_visita=fecha_visita,
                cantidad=cantidad,
                precio_unitario=precio,
                total=total,
                estado="CONFIRMADA",
                tarjeta_marca=marca,
                tarjeta_ultimos4=ultimos4,
            )

        # 2) Se notifica por correo (el resultado también se guarda)
        if enviar_correo_compra(compra):
            messages.success(
                request,
                f"Te enviamos la confirmación a {compra.correo}.",
            )
        else:
            messages.warning(
                request,
                "Tu compra quedó registrada, pero no pudimos enviar el correo "
                "de confirmación. Guarda o imprime este comprobante.",
            )

        # Redirigir evita duplicar la compra si se recarga la página
        return redirect("comprobante", folio=compra.folio)

    return render(
        request,
        "sitios web/comprar_entradas.html",
        {"tipo_entrada": tipo_entrada},
    )


def comprobante(request, folio):
    compra = get_object_or_404(CompraTicket, folio=folio)
    return render(request, "sitios web/comprobante.html", {"compra": compra})

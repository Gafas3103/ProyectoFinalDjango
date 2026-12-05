from django.conf import settings
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.core.validators import RegexValidator, MinLengthValidator, MinValueValidator, MaxValueValidator
from django.db import models


# clases
class LugarCultural(models.Model):
    nombre = models.CharField(max_length=140, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9][A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 .,'&()/\-]*\Z",
        message='El nombre solo permite letras, numeros y signos comunes.',
    )])
    municipio = models.CharField(max_length=100, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü]+(?:[ '\-][A-Za-zÁÉÍÓÚáéíóúÑñÜü]+)*\Z",
        message='Escribe el municipio con letras y espacios.',
    )])
    direccion = models.CharField(max_length=200, blank=True)
    descripcion = models.TextField(max_length=2000, validators=[MinLengthValidator(20)])
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Tradicion(models.Model):
    TIPOS = [
        ('danza', 'Danza y musica'),
        ('gastronomia', 'Gastronomia'),
        ('artesania', 'Artesania'),
        ('celebracion', 'Celebracion'),
        ('relato', 'Relato oral'),
    ]
    nombre = models.CharField(max_length=140, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9][A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 .,'&()/\-]*\Z",
        message='El nombre solo permite letras, numeros y signos comunes.',
    )])
    municipio = models.CharField(max_length=100, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü]+(?:[ '\-][A-Za-zÁÉÍÓÚáéíóúÑñÜü]+)*\Z",
        message='Escribe el municipio con letras y espacios.',
    )])
    tipo = models.CharField(max_length=20, choices=TIPOS)
    epoca = models.CharField(max_length=100, blank=True)
    descripcion = models.TextField(max_length=2000, validators=[MinLengthValidator(20)])
    lugar = models.ForeignKey(LugarCultural, on_delete=models.PROTECT, null=True, blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class RutaCultural(models.Model):
    nombre = models.CharField(max_length=140, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9][A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 .,'&()/\-]*\Z",
        message='El nombre solo permite letras, numeros y signos comunes.',
    )])
    municipio = models.CharField(max_length=100, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü]+(?:[ '\-][A-Za-zÁÉÍÓÚáéíóúÑñÜü]+)*\Z",
        message='Escribe el municipio con letras y espacios.',
    )])
    descripcion = models.TextField(max_length=2000, validators=[MinLengthValidator(20)])
    duracion_minutos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(1440)])
    lugares = models.ManyToManyField(LugarCultural, through='ParadaRuta')
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


# relacion intermedia: guarda el orden de las paradas
class ParadaRuta(models.Model):
    ruta = models.ForeignKey(RutaCultural, on_delete=models.CASCADE, related_name='paradas')
    lugar = models.ForeignKey(LugarCultural, on_delete=models.PROTECT)
    orden = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['orden']
        constraints = [
            models.UniqueConstraint(fields=['ruta', 'lugar'], name='parada_lugar_unico_por_ruta'),
            models.UniqueConstraint(fields=['ruta', 'orden'], name='parada_orden_unico_por_ruta'),
        ]

    def __str__(self):
        return f'{self.ruta_id} · {self.orden}'

class EventoCultural(models.Model):
    nombre = models.CharField(max_length=140, validators=[RegexValidator(
        regex=r"\A[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9][A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 .,'&()/\-]*\Z",
        message='El nombre solo permite letras, numeros y signos comunes.',
    )])
    descripcion = models.TextField(max_length=2000, validators=[MinLengthValidator(20)])
    lugar = models.ForeignKey(LugarCultural, on_delete=models.PROTECT)
    tradicion = models.ForeignKey(Tradicion, on_delete=models.PROTECT, null=True, blank=True)
    fecha_hora = models.DateTimeField()
    cupos_totales = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10000)])
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


# cupos que ocupan las reservas confirmadas de un evento
def cupos_ocupados_evento(evento):
    return evento.reserva_set.filter(activo=True).aggregate(total=Coalesce(Sum('cantidad'), 0))['total']


class Reserva(models.Model):
    ESTADOS = [('confirmada', 'Confirmada'), ('cancelada', 'Cancelada')]
    evento = models.ForeignKey(EventoCultural, on_delete=models.PROTECT)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    cantidad = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    estado = models.CharField(max_length=12, choices=ESTADOS, default='confirmada')
    creada = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['-creada', '-id']
        constraints = [
            # una sola reserva confirmada por persona y evento
            models.UniqueConstraint(fields=['evento', 'usuario'], condition=Q(activo=True), name='una_reserva_activa_por_evento'),
        ]

    def __str__(self):
        return f'{self.usuario_id} · {self.evento_id} · {self.cantidad}'

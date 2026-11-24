from django.core.validators import RegexValidator, MinLengthValidator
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

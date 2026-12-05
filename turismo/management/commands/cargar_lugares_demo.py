from django.core.management.base import BaseCommand
from turismo.models import LugarCultural


# ejemplos
class Command(BaseCommand):
    help = 'Agrega tres lugares ficticios para mostrar el primer avance.'

    def handle(self, *args, **options):
        nombres = ['Casa de la Cultura (ejemplo)', 'Museo Comunitario (ejemplo)', 'Parque de la Memoria (ejemplo)']
        creados = 0
        for nombre in nombres:
            lugar, nuevo = LugarCultural.objects.get_or_create(
                nombre=nombre, municipio='Municipio de ejemplo',
                defaults={
                    'direccion': 'Por confirmar',
                    'descripcion': 'Lugar ficticio de ejemplo. La informacion real se registrara despues de consultar con la comunidad.'
                }
            )
            creados += nuevo
        self.stdout.write(self.style.SUCCESS(f'Lugares de ejemplo agregados: {creados}'))

from django.core.management.base import BaseCommand
from turismo.models import LugarCultural, Tradicion


# ejemplos
class Command(BaseCommand):
    help = 'Agrega tradiciones ficticias para mostrar el segundo avance.'

    def handle(self, *args, **options):
        lugar = LugarCultural.objects.filter(nombre='Casa de la Cultura (ejemplo)', activo=True).first()
        ejemplos = [
            ('Encuentro de saberes (ejemplo)', 'artesania', 'Todo el año'),
            ('Relatos de la comunidad (ejemplo)', 'relato', 'Encuentros mensuales'),
            ('Cocina de nuestra tierra (ejemplo)', 'gastronomia', 'Fines de semana'),
        ]
        creadas = 0
        for nombre, tipo, epoca in ejemplos:
            tradicion, nueva = Tradicion.objects.get_or_create(
                nombre=nombre, municipio=lugar.municipio if lugar else 'Municipio de ejemplo',
                defaults={
                    'tipo': tipo, 'epoca': epoca, 'lugar': lugar,
                    'descripcion': 'Tradicion ficticia para mostrar la aplicacion. La informacion real se completara con la comunidad.'
                }
            )
            creadas += nueva
        self.stdout.write(self.style.SUCCESS(f'Tradiciones de ejemplo agregadas: {creadas}'))

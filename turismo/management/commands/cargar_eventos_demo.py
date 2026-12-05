from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from turismo.models import LugarCultural, Tradicion, EventoCultural


# ejemplos
class Command(BaseCommand):
    help = 'Agrega eventos ficticios para mostrar el cuarto avance. Necesita lugares y tradiciones de ejemplo.'

    def handle(self, *args, **options):
        lugar = LugarCultural.objects.filter(nombre='Casa de la Cultura (ejemplo)', activo=True).first()
        if lugar is None:
            self.stdout.write(self.style.WARNING('Primero ejecuta cargar_lugares_demo y cargar_tradiciones_demo.'))
            return
        tradicion = Tradicion.objects.filter(nombre='Relatos de la comunidad (ejemplo)', activo=True).first()
        base = timezone.localtime().replace(hour=18, minute=0, second=0, microsecond=0)
        ejemplos = [
            ('Noche de relatos (ejemplo)', 14, 40, '0', tradicion),
            ('Taller de tejido (ejemplo)', 21, 15, '25000', None),
            ('Feria de sabores (ejemplo)', 35, 120, '8000', None),
        ]
        creados = 0
        for nombre, dias, cupos, precio, relacionada in ejemplos:
            _, nuevo = EventoCultural.objects.get_or_create(
                nombre=nombre, lugar=lugar,
                defaults={
                    'fecha_hora': base + timedelta(days=dias), 'cupos_totales': cupos, 'precio': Decimal(precio),
                    'tradicion': relacionada if relacionada and relacionada.municipio == lugar.municipio else None,
                    'descripcion': 'Evento ficticio para mostrar la aplicacion. La informacion real se completara con la comunidad.'
                }
            )
            creados += nuevo
        self.stdout.write(self.style.SUCCESS(f'Eventos de ejemplo agregados: {creados}'))

from django.core.management.base import BaseCommand
from turismo.models import LugarCultural, RutaCultural, ParadaRuta


# ejemplos
class Command(BaseCommand):
    help = 'Agrega una ruta ficticia para mostrar el tercer avance. Necesita los lugares de ejemplo.'

    def handle(self, *args, **options):
        lugares = list(LugarCultural.objects.filter(activo=True, nombre__endswith='(ejemplo)').order_by('nombre', 'id')[:3])
        if not lugares:
            self.stdout.write(self.style.WARNING('Primero ejecuta cargar_lugares_demo.'))
            return
        municipio = lugares[0].municipio
        lugares = [lugar for lugar in lugares if lugar.municipio == municipio]
        ruta, nueva = RutaCultural.objects.get_or_create(
            nombre='Recorrido de la memoria (ejemplo)', municipio=municipio,
            defaults={
                'duracion_minutos': 120,
                'descripcion': 'Ruta ficticia para mostrar la aplicacion. La informacion real se completara con la comunidad.'
            }
        )
        if nueva:
            ParadaRuta.objects.bulk_create([ParadaRuta(ruta=ruta, lugar=lugar, orden=n) for n, lugar in enumerate(lugares, start=1)])
        self.stdout.write(self.style.SUCCESS(f'Rutas de ejemplo agregadas: {int(nueva)}'))

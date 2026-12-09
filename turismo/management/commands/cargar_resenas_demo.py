from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from turismo.models import LugarCultural, EventoCultural, Reserva


# ejemplos
class Command(BaseCommand):
    help = ('Crea un evento ficticio que ya se realizo y una reserva a nombre de un usuario, '
            'para poder escribir una reseña. Necesita lugares de ejemplo.')

    def add_arguments(self, parser):
        parser.add_argument('usuario', help='Nombre de usuario que asistio al evento de ejemplo.')

    def handle(self, *args, **options):
        usuario = get_user_model().objects.filter(username=options['usuario']).first()
        if usuario is None:
            raise CommandError('No existe ese usuario. Crealo con createsuperuser.')
        lugar = LugarCultural.objects.filter(nombre='Casa de la Cultura (ejemplo)', activo=True).first()
        if lugar is None:
            self.stdout.write(self.style.WARNING('Primero ejecuta cargar_lugares_demo.'))
            return
        evento, _ = EventoCultural.objects.get_or_create(
            nombre='Festival de la memoria (ejemplo)', lugar=lugar,
            defaults={
                'fecha_hora': timezone.now() - timedelta(days=7), 'cupos_totales': 50, 'precio': Decimal('0'),
                'descripcion': 'Evento ficticio que ya se realizo, para mostrar las reseñas. No es un evento real.'
            }
        )
        _, nueva = Reserva.objects.get_or_create(evento=evento, usuario=usuario, activo=True, defaults={'cantidad': 2})
        self.stdout.write(self.style.SUCCESS(
            'Reserva de ejemplo creada.' if nueva else 'Ese usuario ya tenia la reserva de ejemplo.'))

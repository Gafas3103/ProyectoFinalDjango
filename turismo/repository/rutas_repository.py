from django.db import transaction
from turismo.models import RutaCultural, ParadaRuta
from turismo.textos import clave_texto


# ** Capa de repositorio de rutas culturales: la unica que consulta y guarda en la base (ORM de Django)
class RutasRepository:
    # consultas
    def listar(self, incluir_inactivas=False):
        rutas = RutaCultural.objects.prefetch_related('paradas__lugar').order_by('nombre', 'id')
        if not incluir_inactivas:
            rutas = rutas.filter(activo=True)
        return rutas

    def buscar(self, id):
        return RutaCultural.objects.prefetch_related('paradas__lugar').filter(pk=id).first()

    def buscar_repetida(self, nombre, municipio, excluir_id=None):
        rutas = RutaCultural.objects.all()
        if excluir_id is not None:
            rutas = rutas.exclude(pk=excluir_id)
        for ruta in rutas.only('nombre', 'municipio'):
            if clave_texto(ruta.nombre) == clave_texto(nombre) and clave_texto(ruta.municipio) == clave_texto(municipio):
                return True
        return False

    def lugares_de(self, ruta):
        return [parada.lugar for parada in ruta.paradas.all()]

    # guardar
    @transaction.atomic
    def crear(self, lugares, **data):
        ruta = RutaCultural.objects.create(**data)
        self.guardar_paradas(ruta, lugares)
        return self.buscar(ruta.pk)

    @transaction.atomic
    def actualizar(self, ruta, lugares=None, **data):
        for campo, valor in data.items():
            setattr(ruta, campo, valor)
        ruta.save()
        if lugares is not None:
            ruta.paradas.all().delete()
            self.guardar_paradas(ruta, lugares)
        return self.buscar(ruta.pk)

    def guardar_paradas(self, ruta, lugares):
        ParadaRuta.objects.bulk_create([
            ParadaRuta(ruta=ruta, lugar=lugar, orden=numero) for numero, lugar in enumerate(lugares, start=1)
        ])

    # borrado logico: la fila se conserva
    def desactivar(self, ruta):
        ruta.activo = False
        ruta.save(update_fields=['activo'])

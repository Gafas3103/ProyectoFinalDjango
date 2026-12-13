from turismo.models import LugarCultural
from turismo.textos import clave_texto


# ** Capa de repositorio de lugares culturales: la unica que consulta y guarda en la base (ORM de Django)
class LugaresRepository:
    # consultas
    def listar(self, incluir_inactivos=False):
        lugares = LugarCultural.objects.order_by('nombre', 'id')
        if not incluir_inactivos:
            lugares = lugares.filter(activo=True)
        return lugares

    def buscar(self, id):
        return LugarCultural.objects.filter(pk=id).first()

    def buscar_repetido(self, nombre, municipio, excluir_id=None):
        lugares = LugarCultural.objects.all()
        if excluir_id is not None:
            lugares = lugares.exclude(pk=excluir_id)
        for lugar in lugares.only('nombre', 'municipio'):
            if clave_texto(lugar.nombre) == clave_texto(nombre) and clave_texto(lugar.municipio) == clave_texto(municipio):
                return True
        return False

    def tiene_tradiciones(self, lugar):
        return lugar.tradicion_set.exists()

    def tiene_rutas(self, lugar):
        return lugar.paradaruta_set.exists()

    def tiene_eventos(self, lugar):
        return lugar.eventocultural_set.exists()

    # guardar
    def crear(self, **data):
        return LugarCultural.objects.create(**data)

    def actualizar(self, lugar, **data):
        for campo, valor in data.items():
            setattr(lugar, campo, valor)
        lugar.save()
        return lugar

    # borrado logico: la fila se conserva
    def desactivar(self, lugar):
        lugar.activo = False
        lugar.save(update_fields=['activo'])

from turismo.models import Tradicion
from turismo.textos import clave_texto


# ** Capa de repositorio de tradiciones: la unica que consulta y guarda en la base (ORM de Django)
class TradicionesRepository:
    # consultas
    def listar(self, incluir_inactivas=False):
        tradiciones = Tradicion.objects.select_related('lugar').order_by('nombre', 'id')
        if not incluir_inactivas:
            tradiciones = tradiciones.filter(activo=True)
        return tradiciones

    def buscar(self, id):
        return Tradicion.objects.select_related('lugar').filter(pk=id).first()

    def buscar_repetida(self, nombre, municipio, excluir_id=None):
        tradiciones = Tradicion.objects.all()
        if excluir_id is not None:
            tradiciones = tradiciones.exclude(pk=excluir_id)
        for tradicion in tradiciones.only('nombre', 'municipio'):
            if clave_texto(tradicion.nombre) == clave_texto(nombre) and clave_texto(tradicion.municipio) == clave_texto(municipio):
                return True
        return False

    def tiene_eventos(self, tradicion):
        return tradicion.eventocultural_set.exists()

    # guardar
    def crear(self, **data):
        return Tradicion.objects.create(**data)

    def actualizar(self, tradicion, **data):
        for campo, valor in data.items():
            setattr(tradicion, campo, valor)
        tradicion.save()
        return tradicion

    # borrado logico: la fila se conserva
    def desactivar(self, tradicion):
        tradicion.activo = False
        tradicion.save(update_fields=['activo'])

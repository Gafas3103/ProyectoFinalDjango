from turismo.models import LugarCultural


# clases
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
        lugares = LugarCultural.objects.filter(nombre__iexact=nombre, municipio__iexact=municipio)
        if excluir_id is not None:
            lugares = lugares.exclude(pk=excluir_id)
        return lugares.exists()

    # guardar
    def crear(self, **data):
        return LugarCultural.objects.create(**data)

    def actualizar(self, lugar, **data):
        for campo, valor in data.items():
            setattr(lugar, campo, valor)
        lugar.save()
        return lugar

    def desactivar(self, lugar):
        lugar.activo = False
        lugar.save(update_fields=['activo'])

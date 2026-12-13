from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.rutas_serializer import RutaSerializer
from turismo.service.rutas_service import RutasService


# ** Metodos CRUD de rutas culturales (capa API: recibe la peticion HTTP y responde JSON)
# /api/rutas/       -> GET lista y POST crea
# /api/rutas/<id>/  -> GET consulta, PUT/PATCH actualiza y DELETE desactiva
class RutaListApi(APIView):
    # ** Listar (GET): por peticion API traemos los registros
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivas') == '1'
        rutas = RutasService().listar(incluir)
        return Response(RutaSerializer(rutas, many=True).data)

    # ** Crear (POST): el serializer valida los datos y el service los guarda
    def post(self, request):
        serializer = RutaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            ruta = RutasService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(RutaSerializer(ruta).data, status=status.HTTP_201_CREATED)


class RutaDetailApi(APIView):
    # ** Consultar (GET con id): trae un registro o responde 404
    def get(self, request, id):
        ruta = RutasService().buscar(id)
        if ruta is None:
            return Response({'detail': 'Ruta no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(RutaSerializer(ruta).data)

    # ** Actualizar (PUT cambia todo, PATCH solo los campos enviados)
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        service = RutasService()
        ruta = service.buscar(id)
        if ruta is None:
            return Response({'detail': 'Ruta no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RutaSerializer(ruta, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            ruta = service.actualizar(ruta, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(RutaSerializer(ruta).data)

    # ** Eliminar (DELETE): borrado logico, solo marca activo = False
    def delete(self, request, id):
        service = RutasService()
        ruta = service.buscar(id)
        if ruta is None:
            return Response({'detail': 'Ruta no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        service.desactivar(ruta)
        return Response(status=status.HTTP_204_NO_CONTENT)

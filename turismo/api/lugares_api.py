from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.lugares_serializer import LugarSerializer
from turismo.service.lugares_service import LugaresService


# ** Metodos CRUD de lugares culturales (capa API: recibe la peticion HTTP y responde JSON)
# /api/lugares/       -> GET lista y POST crea
# /api/lugares/<id>/  -> GET consulta, PUT/PATCH actualiza y DELETE desactiva
class LugarListApi(APIView):
    # ** Listar (GET): por peticion API traemos los registros
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivos') == '1'
        lugares = LugaresService().listar(incluir)
        return Response(LugarSerializer(lugares, many=True).data)

    # ** Crear (POST): el serializer valida los datos y el service los guarda
    def post(self, request):
        serializer = LugarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            lugar = LugaresService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(LugarSerializer(lugar).data, status=status.HTTP_201_CREATED)


class LugarDetailApi(APIView):
    # ** Consultar (GET con id): trae un registro o responde 404
    def get(self, request, id):
        lugar = LugaresService().buscar(id)
        if lugar is None:
            return Response({'detail': 'Lugar no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(LugarSerializer(lugar).data)

    # ** Actualizar (PUT cambia todo, PATCH solo los campos enviados)
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        service = LugaresService()
        lugar = service.buscar(id)
        if lugar is None:
            return Response({'detail': 'Lugar no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = LugarSerializer(lugar, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            lugar = service.actualizar(lugar, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(LugarSerializer(lugar).data)

    # ** Eliminar (DELETE): borrado logico, solo marca activo = False
    def delete(self, request, id):
        service = LugaresService()
        lugar = service.buscar(id)
        if lugar is None:
            return Response({'detail': 'Lugar no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        service.desactivar(lugar)
        return Response(status=status.HTTP_204_NO_CONTENT)

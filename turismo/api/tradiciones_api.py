from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.tradiciones_serializer import TradicionSerializer
from turismo.service.tradiciones_service import TradicionesService


# ** Metodos CRUD de tradiciones (capa API: recibe la peticion HTTP y responde JSON)
# /api/tradiciones/       -> GET lista y POST crea
# /api/tradiciones/<id>/  -> GET consulta, PUT/PATCH actualiza y DELETE desactiva
class TradicionListApi(APIView):
    # ** Listar (GET): por peticion API traemos los registros
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivas') == '1'
        tradiciones = TradicionesService().listar(incluir)
        return Response(TradicionSerializer(tradiciones, many=True).data)

    # ** Crear (POST): el serializer valida los datos y el service los guarda
    def post(self, request):
        serializer = TradicionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            tradicion = TradicionesService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TradicionSerializer(tradicion).data, status=status.HTTP_201_CREATED)


class TradicionDetailApi(APIView):
    # ** Consultar (GET con id): trae un registro o responde 404
    def get(self, request, id):
        tradicion = TradicionesService().buscar(id)
        if tradicion is None:
            return Response({'detail': 'Tradicion no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TradicionSerializer(tradicion).data)

    # ** Actualizar (PUT cambia todo, PATCH solo los campos enviados)
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        service = TradicionesService()
        tradicion = service.buscar(id)
        if tradicion is None:
            return Response({'detail': 'Tradicion no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = TradicionSerializer(tradicion, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            tradicion = service.actualizar(tradicion, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TradicionSerializer(tradicion).data)

    # ** Eliminar (DELETE): borrado logico, solo marca activo = False
    def delete(self, request, id):
        service = TradicionesService()
        tradicion = service.buscar(id)
        if tradicion is None:
            return Response({'detail': 'Tradicion no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        service.desactivar(tradicion)
        return Response(status=status.HTTP_204_NO_CONTENT)

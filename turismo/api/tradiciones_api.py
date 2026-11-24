from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.tradiciones_serializer import TradicionSerializer
from turismo.service.tradiciones_service import TradicionesService


# clases
class TradicionListApi(APIView):
    # listar
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivas') == '1'
        tradiciones = TradicionesService().listar(incluir)
        return Response(TradicionSerializer(tradiciones, many=True).data)

    # crear
    def post(self, request):
        serializer = TradicionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            tradicion = TradicionesService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TradicionSerializer(tradicion).data, status=status.HTTP_201_CREATED)


class TradicionDetailApi(APIView):
    # consultar
    def get(self, request, id):
        tradicion = TradicionesService().buscar(id)
        if tradicion is None:
            return Response({'detail': 'Tradicion no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TradicionSerializer(tradicion).data)

    # actualizar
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

    # baja logica
    def delete(self, request, id):
        service = TradicionesService()
        tradicion = service.buscar(id)
        if tradicion is None:
            return Response({'detail': 'Tradicion no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        service.desactivar(tradicion)
        return Response(status=status.HTTP_204_NO_CONTENT)

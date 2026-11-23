from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.lugares_serializer import LugarSerializer
from turismo.service.lugares_service import LugaresService


# clases
class LugarListApi(APIView):
    # listar
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivos') == '1'
        lugares = LugaresService().listar(incluir)
        return Response(LugarSerializer(lugares, many=True).data)

    # crear
    def post(self, request):
        serializer = LugarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            lugar = LugaresService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(LugarSerializer(lugar).data, status=status.HTTP_201_CREATED)


class LugarDetailApi(APIView):
    # consultar
    def get(self, request, id):
        lugar = LugaresService().buscar(id)
        if lugar is None:
            return Response({'detail': 'Lugar no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(LugarSerializer(lugar).data)

    # actualizar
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

    # baja logica
    def delete(self, request, id):
        service = LugaresService()
        lugar = service.buscar(id)
        if lugar is None:
            return Response({'detail': 'Lugar no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        service.desactivar(lugar)
        return Response(status=status.HTTP_204_NO_CONTENT)

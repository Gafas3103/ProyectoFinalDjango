from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.reservas_serializer import ReservaSerializer
from turismo.service.reservas_service import ReservasService


# ** Metodos CRUD de reservas (capa API: recibe la peticion HTTP y responde JSON)
# /api/reservas/       -> GET lista y POST crea
# /api/reservas/<id>/  -> GET consulta, PUT/PATCH actualiza y DELETE desactiva
class ReservaListApi(APIView):
    # ** Listar (GET): cada persona ve las suyas; el administrador ve todas
    def get(self, request):
        incluir = request.query_params.get('incluir_canceladas') == '1'
        reservas = ReservasService().listar(request.user, incluir)
        return Response(ReservaSerializer(reservas, many=True).data)

    # ** Crear (POST): el usuario siempre es quien hace la peticion
    def post(self, request):
        serializer = ReservaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            reserva = ReservasService().crear(request.user, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ReservaSerializer(reserva).data, status=status.HTTP_201_CREATED)


class ReservaDetailApi(APIView):
    def buscar(self, request, id):
        return ReservasService().buscar(id, request.user)

    # ** Consultar (GET con id): trae un registro o responde 404
    def get(self, request, id):
        reserva = self.buscar(request, id)
        if reserva is None:
            return Response({'detail': 'Reserva no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ReservaSerializer(reserva).data)

    # ** Actualizar (PUT o PATCH): solo cambia la cantidad
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        reserva = self.buscar(request, id)
        if reserva is None:
            return Response({'detail': 'Reserva no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReservaSerializer(reserva, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        try:
            reserva = ReservasService().actualizar(
                reserva, datos.get('evento', reserva.evento), datos.get('cantidad', reserva.cantidad))
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ReservaSerializer(reserva).data)

    # ** Eliminar (DELETE): cancela y libera los cupos
    def delete(self, request, id):
        reserva = self.buscar(request, id)
        if reserva is None:
            return Response({'detail': 'Reserva no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            ReservasService().cancelar(reserva)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)

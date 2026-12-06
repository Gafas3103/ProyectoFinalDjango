from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.eventos_serializer import EventoSerializer
from turismo.service.eventos_service import EventosService


# clases
class EventoListApi(APIView):
    # listar
    def get(self, request):
        incluir = request.query_params.get('incluir_inactivos') == '1'
        eventos = EventosService().listar(incluir)
        return Response(EventoSerializer(eventos, many=True).data)

    # crear
    def post(self, request):
        serializer = EventoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            evento = EventosService().crear(**serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(EventoSerializer(evento).data, status=status.HTTP_201_CREATED)


class EventoDetailApi(APIView):
    # consultar
    def get(self, request, id):
        evento = EventosService().buscar(id)
        if evento is None:
            return Response({'detail': 'Evento no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(EventoSerializer(evento).data)

    # actualizar
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        service = EventosService()
        evento = service.buscar(id)
        if evento is None:
            return Response({'detail': 'Evento no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = EventoSerializer(evento, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            evento = service.actualizar(evento, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(EventoSerializer(evento).data)

    # baja logica
    def delete(self, request, id):
        service = EventosService()
        evento = service.buscar(id)
        if evento is None:
            return Response({'detail': 'Evento no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            service.desactivar(evento)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from turismo.serializers.resenas_serializer import ResenaSerializer
from turismo.service.resenas_service import ResenasService

NO_ENCONTRADA = {'detail': 'Resena no encontrada.'}
SOLO_AUTOR = {'detail': 'Solo quien escribio la resena o un administrador puede cambiarla.'}


# ** Metodos CRUD de reseñas (capa API: recibe la peticion HTTP y responde JSON)
# /api/resenas/       -> GET lista y POST crea
# /api/resenas/<id>/  -> GET consulta, PUT/PATCH actualiza y DELETE desactiva
class ResenaListApi(APIView):
    # ** Listar (GET): las reseñas vigentes son públicas; ?evento=ID filtra y ?mias=1 muestra las propias
    def get(self, request):
        parametros = request.query_params
        evento = parametros.get('evento')
        if evento is not None and not evento.isdigit():
            return Response({'evento': ['Debe ser el numero de un evento.']}, status=status.HTTP_400_BAD_REQUEST)
        resenas = ResenasService().listar(
            request.user, int(evento) if evento else None,
            parametros.get('mias') == '1', parametros.get('incluir_inactivas') == '1')
        return Response(ResenaSerializer(resenas, many=True, context={'request': request}).data)

    # ** Crear (POST): la autoria sale de la reserva, que debe ser de quien hace la peticion
    def post(self, request):
        serializer = ResenaSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        try:
            resena = ResenasService().crear(request.user, **serializer.validated_data)
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ResenaSerializer(resena, context={'request': request}).data, status=status.HTTP_201_CREATED)


class ResenaDetailApi(APIView):
    # ** Consultar (GET con id): trae un registro o responde 404
    def get(self, request, id):
        resena = ResenasService().buscar(id, request.user)
        if resena is None:
            return Response(NO_ENCONTRADA, status=status.HTTP_404_NOT_FOUND)
        return Response(ResenaSerializer(resena, context={'request': request}).data)

    # ** Actualizar (PUT cambia todo, PATCH solo los campos enviados): solo calificacion y comentario
    def put(self, request, id):
        return self.actualizar(request, id, partial=False)

    def patch(self, request, id):
        return self.actualizar(request, id, partial=True)

    def actualizar(self, request, id, partial):
        servicio = ResenasService()
        resena = servicio.buscar(id, request.user)
        if resena is None:
            return Response(NO_ENCONTRADA, status=status.HTTP_404_NOT_FOUND)
        if not servicio.es_autor_o_admin(resena, request.user):
            return Response(SOLO_AUTOR, status=status.HTTP_403_FORBIDDEN)
        serializer = ResenaSerializer(resena, data=request.data, partial=partial, context={'request': request})
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        if 'reserva' in datos and datos['reserva'].pk != resena.reserva_id:
            return Response({'detail': 'No puedes cambiar la reserva de una resena.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            resena = servicio.actualizar(
                resena, datos.get('calificacion', resena.calificacion), datos.get('comentario', resena.comentario))
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ResenaSerializer(resena, context={'request': request}).data)

    # ** Eliminar (DELETE): la reseña se conserva pero deja de mostrarse
    def delete(self, request, id):
        servicio = ResenasService()
        resena = servicio.buscar(id, request.user)
        if resena is None:
            return Response(NO_ENCONTRADA, status=status.HTTP_404_NOT_FOUND)
        if not servicio.es_autor_o_admin(resena, request.user):
            return Response(SOLO_AUTOR, status=status.HTTP_403_FORBIDDEN)
        servicio.eliminar(resena)
        return Response(status=status.HTTP_204_NO_CONTENT)

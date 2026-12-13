from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from customers.api.customers_api import CustomerApi, CustomerDetailApi, CustomerSearchApi
from customers.api.typedocument_api import TypeDocumentApi, TypeDocumentDetailApi
from turismo.api.lugares_api import LugarListApi, LugarDetailApi
from turismo.views import inicio, tradiciones, rutas, eventos, reservas, resenas
from turismo.api.resenas_api import ResenaListApi, ResenaDetailApi
from turismo.api.reservas_api import ReservaListApi, ReservaDetailApi
from turismo.api.eventos_api import EventoListApi, EventoDetailApi
from turismo.api.rutas_api import RutaListApi, RutaDetailApi
from turismo.api.tradiciones_api import TradicionListApi, TradicionDetailApi


# ** Rutas: las pantallas HTML (sin /api) y los endpoints de la API (/api/...)
# customers/ y typedocuments/ son el ejercicio anterior de la clase
urlpatterns = [
    path('', inicio, name='inicio'),
    path('tradiciones/', tradiciones, name='tradiciones-pantalla'),
    path('api/tradiciones/', TradicionListApi.as_view(), name='tradiciones'),
    path('api/tradiciones/<int:id>/', TradicionDetailApi.as_view(), name='tradicion-detail'),
    path('eventos/', eventos, name='eventos-pantalla'),
    path('api/eventos/', EventoListApi.as_view(), name='eventos'),
    path('api/eventos/<int:id>/', EventoDetailApi.as_view(), name='evento-detail'),
    path('reservas/', reservas, name='reservas-pantalla'),
    path('api/reservas/', ReservaListApi.as_view(), name='reservas'),
    path('api/reservas/<int:id>/', ReservaDetailApi.as_view(), name='reserva-detail'),
    path('resenas/', resenas, name='resenas-pantalla'),
    path('api/resenas/', ResenaListApi.as_view(), name='resenas'),
    path('api/resenas/<int:id>/', ResenaDetailApi.as_view(), name='resena-detail'),
    path('rutas/', rutas, name='rutas-pantalla'),
    path('api/rutas/', RutaListApi.as_view(), name='rutas'),
    path('api/rutas/<int:id>/', RutaDetailApi.as_view(), name='ruta-detail'),
    path('api/lugares/', LugarListApi.as_view(), name='lugares'),
    path('api/lugares/<int:id>/', LugarDetailApi.as_view(), name='lugar-detail'),
    path('admin/', admin.site.urls),
    path('customers/', CustomerApi.as_view(), name='customers'),
    path('customers/search/', CustomerSearchApi.as_view(), name='customer-search'),
    path('customers/<int:id>/', CustomerDetailApi.as_view(), name='customer-detail'),
    path('typedocuments/', TypeDocumentApi.as_view(), name='typedocuments'),
    path('typedocuments/<int:id>/', TypeDocumentDetailApi.as_view(), name='typedocument-detail'),
    # ** Login: con usuario y clave entrega los tokens access y refresh
    path('api/token/', TokenObtainPairView.as_view(), name='token-obtain'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]

from django.contrib import admin
from turismo.models import LugarCultural, Tradicion, RutaCultural, EventoCultural, Reserva, Resena


@admin.register(LugarCultural)
class LugarAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'municipio']

    # conservar los registros
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Tradicion)
class TradicionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'tipo', 'activo']
    list_filter = ['tipo', 'activo']
    search_fields = ['nombre', 'municipio']

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(RutaCultural)
class RutaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'duracion_minutos', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'municipio']

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(EventoCultural)
class EventoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'lugar', 'fecha_hora', 'cupos_totales', 'precio', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre']

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ['evento', 'usuario', 'cantidad', 'estado', 'activo']
    list_filter = ['estado', 'activo']
    search_fields = ['evento__nombre', 'usuario__username']

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['reserva', 'calificacion', 'creada', 'activo']
    list_filter = ['calificacion', 'activo']
    search_fields = ['reserva__evento__nombre', 'reserva__usuario__username']

    def has_delete_permission(self, request, obj=None):
        return False

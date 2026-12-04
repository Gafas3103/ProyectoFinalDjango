from django.contrib import admin
from turismo.models import LugarCultural, Tradicion, RutaCultural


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

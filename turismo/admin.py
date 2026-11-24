from django.contrib import admin
from turismo.models import LugarCultural, Tradicion


@admin.register(LugarCultural)
class LugarAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'municipio']


@admin.register(Tradicion)
class TradicionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'municipio', 'tipo', 'activo']
    list_filter = ['tipo', 'activo']
    search_fields = ['nombre', 'municipio']

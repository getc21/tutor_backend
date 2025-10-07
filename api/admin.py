from django.contrib import admin
from .models import Tesis, SeccionTesis, Interaccion, Retroalimentacion


@admin.register(Tesis)
class TesisAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'estudiante', 'estado', 'fecha_creacion', 'fecha_actualizacion']
    list_filter = ['estado', 'fecha_creacion']
    search_fields = ['titulo', 'estudiante__username', 'estudiante__email']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('estudiante', 'titulo', 'estado')
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SeccionTesis)
class SeccionTesisAdmin(admin.ModelAdmin):
    list_display = ['get_titulo_tesis', 'tipo_seccion', 'orden', 'fecha_actualizacion']
    list_filter = ['tipo_seccion', 'fecha_actualizacion']
    search_fields = ['tesis__titulo', 'contenido']
    readonly_fields = ['fecha_actualizacion']
    
    fieldsets = (
        ('Información', {
            'fields': ('tesis', 'tipo_seccion', 'orden')
        }),
        ('Contenido', {
            'fields': ('contenido',)
        }),
        ('Metadatos', {
            'fields': ('fecha_actualizacion',),
            'classes': ('collapse',)
        }),
    )
    
    def get_titulo_tesis(self, obj):
        return obj.tesis.titulo
    get_titulo_tesis.short_description = 'Tesis'


@admin.register(Interaccion)
class InteraccionAdmin(admin.ModelAdmin):
    list_display = ['get_titulo_tesis', 'tipo', 'fecha', 'get_pregunta_preview']
    list_filter = ['tipo', 'fecha']
    search_fields = ['tesis__titulo', 'pregunta', 'respuesta']
    readonly_fields = ['fecha']
    
    fieldsets = (
        ('Información', {
            'fields': ('tesis', 'seccion', 'tipo', 'fecha')
        }),
        ('Contenido', {
            'fields': ('pregunta', 'respuesta')
        }),
    )
    
    def get_titulo_tesis(self, obj):
        return obj.tesis.titulo
    get_titulo_tesis.short_description = 'Tesis'
    
    def get_pregunta_preview(self, obj):
        return obj.pregunta[:50] + '...' if len(obj.pregunta) > 50 else obj.pregunta
    get_pregunta_preview.short_description = 'Pregunta'


@admin.register(Retroalimentacion)
class RetroalimentacionAdmin(admin.ModelAdmin):
    list_display = ['get_seccion', 'prioridad', 'atendida', 'fecha_creacion']
    list_filter = ['prioridad', 'atendida', 'fecha_creacion']
    search_fields = ['seccion__tesis__titulo', 'contenido']
    readonly_fields = ['fecha_creacion', 'fecha_atencion']
    
    fieldsets = (
        ('Información', {
            'fields': ('seccion', 'prioridad', 'atendida')
        }),
        ('Contenido', {
            'fields': ('contenido',)
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_atencion'),
            'classes': ('collapse',)
        }),
    )
    
    def get_seccion(self, obj):
        return f"{obj.seccion.tesis.titulo} - {obj.seccion.get_tipo_seccion_display()}"
    get_seccion.short_description = 'Sección'
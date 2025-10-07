from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Tesis, SeccionTesis, Interaccion, Retroalimentacion


class UserSerializer(serializers.ModelSerializer):
    """Serializer para el modelo User"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class RetroalimentacionSerializer(serializers.ModelSerializer):
    """Serializer para retroalimentaciones"""
    class Meta:
        model = Retroalimentacion
        fields = ['id', 'seccion', 'contenido', 'prioridad', 'atendida', 
                  'fecha_creacion', 'fecha_atencion']
        read_only_fields = ['id', 'fecha_creacion']


class SeccionTesisSerializer(serializers.ModelSerializer):
    """Serializer para secciones de tesis"""
    retroalimentaciones = RetroalimentacionSerializer(many=True, read_only=True)
    tipo_seccion_display = serializers.CharField(source='get_tipo_seccion_display', read_only=True)
    
    class Meta:
        model = SeccionTesis
        fields = ['id', 'tesis', 'tipo_seccion', 'tipo_seccion_display', 
                  'contenido', 'orden', 'fecha_actualizacion', 'retroalimentaciones']
        read_only_fields = ['id', 'fecha_actualizacion']


class SeccionTesisCreateSerializer(serializers.ModelSerializer):
    """Serializer simplificado para crear/actualizar secciones"""
    class Meta:
        model = SeccionTesis
        fields = ['id', 'tipo_seccion', 'contenido', 'orden']
        read_only_fields = ['id']


class InteraccionSerializer(serializers.ModelSerializer):
    """Serializer para interacciones con el tutor"""
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    seccion_nombre = serializers.SerializerMethodField()
    
    class Meta:
        model = Interaccion
        fields = ['id', 'tesis', 'seccion', 'seccion_nombre', 'tipo', 
                  'tipo_display', 'pregunta', 'respuesta', 'fecha']
        read_only_fields = ['id', 'fecha', 'respuesta']
    
    def get_seccion_nombre(self, obj):
        if obj.seccion:
            return obj.seccion.get_tipo_seccion_display()
        return None


class TesisSerializer(serializers.ModelSerializer):
    """Serializer completo para tesis"""
    estudiante = UserSerializer(read_only=True)
    secciones = SeccionTesisSerializer(many=True, read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    class Meta:
        model = Tesis
        fields = ['id', 'estudiante', 'titulo', 'estado', 'estado_display',
                  'fecha_creacion', 'fecha_actualizacion', 'secciones']
        read_only_fields = ['id', 'fecha_creacion', 'fecha_actualizacion']


class TesisCreateSerializer(serializers.ModelSerializer):
    """Serializer simplificado para crear tesis"""
    class Meta:
        model = Tesis
        fields = ['id', 'titulo', 'estado']
        read_only_fields = ['id']


class ConsultaTutorSerializer(serializers.Serializer):
    """Serializer para consultas al tutor"""
    tesis_id = serializers.IntegerField()
    seccion_id = serializers.IntegerField(required=False, allow_null=True)
    pregunta = serializers.CharField()
    tipo = serializers.ChoiceField(
        choices=['consulta', 'analisis', 'sugerencia'],
        default='consulta'
    )


class AnalisisSeccionSerializer(serializers.Serializer):
    """Serializer para análisis de secciones"""
    seccion_id = serializers.IntegerField()
    generar_retroalimentacion = serializers.BooleanField(default=True)
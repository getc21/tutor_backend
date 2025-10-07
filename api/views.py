from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.contrib.auth.models import User

from .models import Tesis, SeccionTesis, Interaccion, Retroalimentacion
from .serializers import (
    TesisSerializer, TesisCreateSerializer,
    SeccionTesisSerializer, SeccionTesisCreateSerializer,
    InteraccionSerializer, RetroalimentacionSerializer,
    ConsultaTutorSerializer, AnalisisSeccionSerializer
)
from .services.gemini_service import gemini_service


class TesisViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar tesis"""
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return TesisCreateSerializer
        return TesisSerializer
    
    def get_queryset(self):
        # Retornar todas las tesis sin filtrar por usuario
        return Tesis.objects.all()
    
    def perform_create(self, serializer):
        # Modificar para usar un usuario por defecto
        usuario_default = User.objects.first()  # O crea uno si no existe
        serializer.save(estudiante=usuario_default)

    @action(detail=True, methods=['get'])
    def interacciones(self, request, pk=None):
        """Obtener historial de interacciones de una tesis"""
        tesis = self.get_object()
        interacciones = tesis.interacciones.all()[:20]  # Últimas 20
        serializer = InteraccionSerializer(interacciones, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def resumen_retroalimentaciones(self, request, pk=None):
        """Obtener resumen de retroalimentaciones pendientes"""
        tesis = self.get_object()
        
        retroalimentaciones_pendientes = Retroalimentacion.objects.filter(
            seccion__tesis=tesis,
            atendida=False
        ).select_related('seccion')
        
        resumen = {
            'total_pendientes': retroalimentaciones_pendientes.count(),
            'por_prioridad': {
                'alta': retroalimentaciones_pendientes.filter(prioridad='alta').count(),
                'media': retroalimentaciones_pendientes.filter(prioridad='media').count(),
                'baja': retroalimentaciones_pendientes.filter(prioridad='baja').count(),
            },
            'retroalimentaciones': RetroalimentacionSerializer(
                retroalimentaciones_pendientes[:10], 
                many=True
            ).data
        }
        
        return Response(resumen)


class SeccionTesisViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar secciones de tesis"""
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return SeccionTesisCreateSerializer
        return SeccionTesisSerializer
    
    def get_queryset(self):
        # Solo secciones de tesis del usuario
        return SeccionTesis.objects.filter(
            tesis__estudiante=self.request.user
        ).select_related('tesis').prefetch_related('retroalimentaciones')
    
    @action(detail=True, methods=['post'])
    def analizar(self, request, pk=None):
        """Analizar una sección y generar retroalimentación"""
        seccion = self.get_object()
        
        if not seccion.contenido or len(seccion.contenido.strip()) < 50:
            return Response(
                {'error': 'La sección debe tener al menos 50 caracteres para ser analizada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Analizar con Gemini
            resultado = gemini_service.analizar_seccion(
                tipo_seccion=seccion.get_tipo_seccion_display(),
                contenido=seccion.contenido
            )
            
            # Crear retroalimentaciones
            retroalimentaciones_creadas = []
            for sugerencia in resultado.get('sugerencias', []):
                retro = Retroalimentacion.objects.create(
                    seccion=seccion,
                    contenido=sugerencia['contenido'],
                    prioridad=sugerencia['prioridad']
                )
                retroalimentaciones_creadas.append(retro)
            
            # Guardar interacción
            Interaccion.objects.create(
                tesis=seccion.tesis,
                seccion=seccion,
                tipo='analisis',
                pregunta=f"Análisis de {seccion.get_tipo_seccion_display()}",
                respuesta=resultado.get('analisis_general', 'Análisis completado')
            )
            
            return Response({
                'analisis_general': resultado.get('analisis_general'),
                'aspectos_positivos': resultado.get('aspectos_positivos', []),
                'retroalimentaciones': RetroalimentacionSerializer(
                    retroalimentaciones_creadas, 
                    many=True
                ).data
            })
            
        except Exception as e:
            return Response(
                {'error': f'Error al analizar la sección: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def solicitar_sugerencias(self, request, pk=None):
        """Solicitar sugerencias específicas para una sección"""
        seccion = self.get_object()
        
        if not seccion.contenido or len(seccion.contenido.strip()) < 30:
            return Response(
                {'error': 'La sección debe tener contenido para generar sugerencias'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            sugerencias = gemini_service.generar_sugerencias_especificas(
                tipo_seccion=seccion.get_tipo_seccion_display(),
                contenido=seccion.contenido
            )
            
            # Crear retroalimentaciones
            retroalimentaciones_creadas = []
            for sugerencia in sugerencias:
                retro = Retroalimentacion.objects.create(
                    seccion=seccion,
                    contenido=sugerencia['contenido'],
                    prioridad=sugerencia['prioridad']
                )
                retroalimentaciones_creadas.append(retro)
            
            return Response(
                RetroalimentacionSerializer(retroalimentaciones_creadas, many=True).data
            )
            
        except Exception as e:
            return Response(
                {'error': f'Error al generar sugerencias: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def evaluar_completitud(self, request, pk=None):
        """Evaluar si la sección está completa"""
        seccion = self.get_object()
        
        if not seccion.contenido:
            return Response({
                'esta_completa': False,
                'porcentaje_completitud': 0,
                'elementos_faltantes': ['Agregar contenido a la sección'],
                'comentario': 'La sección está vacía'
            })
        
        try:
            evaluacion = gemini_service.evaluar_completitud(
                tipo_seccion=seccion.get_tipo_seccion_display(),
                contenido=seccion.contenido
            )
            return Response(evaluacion)
            
        except Exception as e:
            return Response(
                {'error': f'Error al evaluar completitud: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RetroalimentacionViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar retroalimentaciones"""
    permission_classes = [AllowAny]
    serializer_class = RetroalimentacionSerializer
    
    def get_queryset(self):
        return Retroalimentacion.objects.filter(
            seccion__tesis__estudiante=self.request.user
        ).select_related('seccion', 'seccion__tesis')
    
    @action(detail=True, methods=['post'])
    def marcar_atendida(self, request, pk=None):
        """Marcar una retroalimentación como atendida"""
        retroalimentacion = self.get_object()
        retroalimentacion.atendida = True
        retroalimentacion.fecha_atencion = timezone.now()
        retroalimentacion.save()
        
        serializer = self.get_serializer(retroalimentacion)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pendientes(self, request):
        """Obtener todas las retroalimentaciones pendientes del usuario"""
        pendientes = self.get_queryset().filter(atendida=False)
        serializer = self.get_serializer(pendientes, many=True)
        return Response(serializer.data)


class TutorViewSet(viewsets.ViewSet):
    """ViewSet para interacciones con el tutor IA"""
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def consulta(self, request):
        try:
            serializer = ConsultaTutorSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            data = serializer.validated_data
            tesis = get_object_or_404(Tesis, id=data['tesis_id'])
            
            contexto = None
            if data.get('seccion_id'):
                seccion = get_object_or_404(
                    SeccionTesis,
                    id=data['seccion_id'],
                    tesis=tesis
                )
                contexto = seccion.contenido
            
            respuesta = gemini_service.responder_consulta(
                pregunta=data['pregunta'],
                contexto_seccion=contexto
            )
            
            return Response({
                'respuesta': respuesta
            })
            
        except Exception as e:
            return Response(
                {'error': f"Error en la consulta: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
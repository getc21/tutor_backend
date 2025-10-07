from django.db import models
from django.contrib.auth.models import User

class Tesis(models.Model):
    """Modelo para almacenar las tesis de los estudiantes"""
    
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('revision', 'En Revisión'),
        ('completado', 'Completado'),
    ]
    
    estudiante = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tesis')
    titulo = models.CharField(max_length=500)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='borrador')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Tesis"
        ordering = ['-fecha_actualizacion']
    
    def __str__(self):
        return f"{self.titulo} - {self.estudiante.username}"


class SeccionTesis(models.Model):
    """Modelo para las secciones de una tesis"""
    
    TIPO_SECCION_CHOICES = [
        ('resumen', 'Resumen'),
        ('introduccion', 'Introducción'),
        ('marco_teorico', 'Marco Teórico'),
        ('metodologia', 'Metodología'),
        ('resultados', 'Resultados'),
        ('discusion', 'Discusión'),
        ('conclusiones', 'Conclusiones'),
        ('bibliografia', 'Bibliografía'),
        ('anexos', 'Anexos'),
    ]
    
    tesis = models.ForeignKey(Tesis, on_delete=models.CASCADE, related_name='secciones')
    tipo_seccion = models.CharField(max_length=50, choices=TIPO_SECCION_CHOICES)
    contenido = models.TextField(blank=True)
    orden = models.IntegerField(default=0)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['orden']
        unique_together = ['tesis', 'tipo_seccion']
    
    def __str__(self):
        return f"{self.get_tipo_seccion_display()} - {self.tesis.titulo}"


class Interaccion(models.Model):
    """Modelo para el historial de interacciones con el tutor"""
    
    TIPO_INTERACCION_CHOICES = [
        ('consulta', 'Consulta General'),
        ('analisis', 'Análisis de Sección'),
        ('sugerencia', 'Solicitud de Sugerencias'),
    ]
    
    tesis = models.ForeignKey(Tesis, on_delete=models.CASCADE, related_name='interacciones')
    seccion = models.ForeignKey(SeccionTesis, on_delete=models.SET_NULL, null=True, blank=True, related_name='interacciones')
    tipo = models.CharField(max_length=20, choices=TIPO_INTERACCION_CHOICES)
    pregunta = models.TextField()
    respuesta = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-fecha']
        verbose_name_plural = "Interacciones"
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.fecha.strftime('%Y-%m-%d %H:%M')}"


class Retroalimentacion(models.Model):
    """Modelo para almacenar retroalimentaciones específicas"""
    
    PRIORIDAD_CHOICES = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
    ]
    
    seccion = models.ForeignKey(SeccionTesis, on_delete=models.CASCADE, related_name='retroalimentaciones')
    contenido = models.TextField()
    prioridad = models.CharField(max_length=10, choices=PRIORIDAD_CHOICES, default='media')
    atendida = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_atencion = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name_plural = "Retroalimentaciones"
    
    def __str__(self):
        return f"Retroalimentación para {self.seccion.get_tipo_seccion_display()}"

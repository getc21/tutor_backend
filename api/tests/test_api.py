"""
Script para probar la API del tutor de tesis
Ejecutar: python manage.py shell < test_api.py
O en el shell de Django: exec(open('test_api.py').read())
"""

from django.contrib.auth.models import User
from api.models import Tesis, SeccionTesis, Interaccion, Retroalimentacion
from api.services.gemini_service import gemini_service

# Crear usuario de prueba (si no existe)
user, created = User.objects.get_or_create(
    username='estudiante_test',
    defaults={
        'email': 'estudiante@test.com',
        'first_name': 'Estudiante',
        'last_name': 'Prueba'
    }
)
if created:
    user.set_password('test123')
    user.save()
    print("✓ Usuario de prueba creado")
else:
    print("✓ Usuario de prueba ya existe")

# Crear tesis de prueba
tesis, created = Tesis.objects.get_or_create(
    estudiante=user,
    titulo='Análisis del impacto de la inteligencia artificial en la educación',
    defaults={'estado': 'borrador'}
)
if created:
    print("✓ Tesis de prueba creada")
else:
    print("✓ Tesis de prueba ya existe")

# Crear sección de introducción
introduccion, created = SeccionTesis.objects.get_or_create(
    tesis=tesis,
    tipo_seccion='introduccion',
    defaults={
        'orden': 1,
        'contenido': """
La inteligencia artificial ha revolucionado múltiples sectores de la sociedad moderna, 
y la educación no es la excepción. En los últimos años, hemos sido testigos de cómo 
las tecnologías basadas en IA han comenzado a transformar los métodos tradicionales 
de enseñanza y aprendizaje.

Esta investigación se centra en analizar el impacto que estas tecnologías están 
teniendo en el ámbito educativo, específicamente en instituciones de educación superior. 
Se explorarán tanto los beneficios como los desafíos que presentan estas herramientas.

El objetivo principal de este estudio es proporcionar un análisis comprensivo que 
pueda servir como guía para instituciones educativas que buscan implementar soluciones 
de IA de manera efectiva y ética.
"""
    }
)
if created:
    print("✓ Sección de introducción creada")
else:
    print("✓ Sección de introducción ya existe")

print("\n" + "="*60)
print("DATOS DE PRUEBA CREADOS EXITOSAMENTE")
print("="*60)
print(f"\nUsuario: {user.username}")
print(f"Tesis: {tesis.titulo}")
print(f"Secciones: {tesis.secciones.count()}")
print("\n" + "="*60)
print("CREDENCIALES PARA LOGIN:")
print("="*60)
print(f"Username: {user.username}")
print(f"Password: test123")
print("\n" + "="*60)
print("ENDPOINTS DISPONIBLES:")
print("="*60)
print("GET    /api/tesis/                    - Listar tesis")
print("POST   /api/tesis/                    - Crear tesis")
print("GET    /api/tesis/{id}/               - Ver tesis")
print("POST   /api/secciones/{id}/analizar/  - Analizar sección")
print("POST   /api/tutor/consulta/           - Consultar al tutor")
print("GET    /api/retroalimentaciones/      - Ver retroalimentaciones")
print("\n" + "="*60)

# Probar el servicio de Gemini (opcional)
print("\nProbando conexión con Gemini...")
try:
    test_response = gemini_service.responder_consulta(
        "¿Qué elementos debe tener una buena introducción de tesis?"
    )
    print("✓ Conexión con Gemini exitosa")
    print(f"Respuesta de prueba: {test_response[:100]}...")
except Exception as e:
    print(f"✗ Error al conectar con Gemini: {str(e)}")
    print("Verifica tu GEMINI_API_KEY en el archivo .env")

print("\n" + "="*60)
print("Ejecuta: python manage.py runserver")
print("Luego visita: http://localhost:8000/admin")
print("="*60)
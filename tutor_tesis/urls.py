from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    # Remover o comentar la siguiente línea si no necesitas login en navegador
    # path('api-auth/', include('rest_framework.urls')),
]
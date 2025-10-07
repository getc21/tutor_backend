from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TesisViewSet,
    SeccionTesisViewSet,
    RetroalimentacionViewSet,
    TutorViewSet
)

router = DefaultRouter()
router.register(r'tesis', TesisViewSet, basename='tesis')
router.register(r'secciones', SeccionTesisViewSet, basename='seccion')
router.register(r'retroalimentaciones', RetroalimentacionViewSet, basename='retroalimentacion')
router.register(r'tutor', TutorViewSet, basename='tutor')

urlpatterns = [
    path('', include(router.urls)),
]
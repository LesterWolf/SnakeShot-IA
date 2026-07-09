
from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # Redirige la raiz del sitio directamente al escaner
    path('', RedirectView.as_view(pattern_name='escaner_web', permanent=False)),

    # Ruta para el navegador web (Frontend HTML)
    path('escaner/', views.escaner_web, name='escaner_web'),

    # Catálogo de especies y ficha de detalle
    path('especies/', views.listado_especies, name='listado_especies'),
    path('especies/<int:id_clase>/', views.ficha_detalle, name='ficha_detalle'),

    # Tu ruta original para el comando curl o la App móvil (API)
    path('api/escanear/', views.escanear_serpiente, name='api_escanear'),
]
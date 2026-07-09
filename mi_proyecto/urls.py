
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls), 
    path('', include('mi_app.urls')), # Recuerda cambiar 'mi_app' por el nombre real de tu app
]

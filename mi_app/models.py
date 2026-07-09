from django.db import models

from django.db import models

class EspecieSerpiente(models.Model):
    # El ID único (0 al 34) que debe coincidir con el índice alfabético que generó tu IA
    id_clase = models.IntegerField(unique=True, primary_key=True, help_text="Índice de la clase devuelto por el modelo .h5")
    
    # Datos Biológicos Básicos
    nombre_cientifico = models.CharField(max_length=100, unique=True)
    nombre_comun = models.CharField(max_length=150)
    rango_geografico = models.TextField(help_text="Zonas o países donde habita")
    
    # Características Visuales (Ayuda para el informe de la Ing. Moreno)
    colores_principales = models.CharField(max_length=200, help_text="Colores base de la piel")
    patron_manchas = models.CharField(max_length=200, help_text="Patrón visual: bandas, diamantes, lisa...")
    tipo_escama = models.CharField(max_length=100, help_text="Ej. Quilladas o Lisas")
    
    # Información Médica Crítica (Esencia de la App Móvil)
    es_venenosa = models.BooleanField(default=False, help_text="¿Representa un peligro mortal?")
    nivel_peligrosidad = models.CharField(
        max_length=20, 
        choices=[('Nula', 'Nula'), ('Baja', 'Baja'), ('Moderada', 'Moderada'), ('Alta', 'Alta')],
        default='Nula'
    )
    
    # Recomendaciones y primeros auxilios
    sintomas_mordedura = models.TextField(blank=True, null=True, help_text="Qué se siente si te muerde")
    recomendaciones_seguridad = models.TextField(help_text="Primeros auxilios o qué hacer si la ves")
    
    # Fecha de registro en el backend
    creado_el = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id_clase} - {self.nombre_comun} ({self.nombre_cientifico})"

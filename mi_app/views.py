from django.shortcuts import render, get_object_or_404

import os
import numpy as np
from django.conf import settings
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from PIL import Image

# Librerías de la IA
import tensorflow as tf
from tensorflow.keras.models import load_model

# Importar tabla de la base de datos
from .models import EspecieSerpiente

# 1. Cargar el modelo .h5/.keras al iniciar el servidor 
MODEL_PATH = os.path.join(settings.BASE_DIR, 'ia_models', 'modelo_serpientes_efficientnetv2s.keras')
print(" Cargando el modelo de Inteligencia Artificial en Django...")
model_serpientes = load_model(MODEL_PATH)
print(" ¡Modelo EfficientNet cargado exitosamente!")

# Umbral mínimo de confianza para aceptar una predicción como válida.
UMBRAL_CONFIANZA_MINIMA = 25.0

CLASES_SERPIENTES = [
    'agkistrodon_contortrix',       # 0
    'agkistrodon_piscivorus',       # 1
    'coluber_constrictor',          # 2
    'crotalus_atrox',               # 3
    'crotalus_horridus',            # 4
    'crotalus_ruber',               # 5
    'crotalus_scutulatus',          # 6
    'crotalus_viridis',             # 7
    'diadophis_punctatus',          # 8
    'haldea_striatula',             # 9
    'heterodon_platirhinos',        # 10
    'lampropeltis_californiae',     # 11
    'lampropeltis_triangulum',      # 12
    'masticophis_flagellum',        # 13
    'natrix_natrix',                # 14
    'nerodia_erythrogaster',        # 15
    'nerodia_fasciata',             # 16
    'nerodia_rhombifer',            # 17
    'nerodia_sipedon',              # 18
    'opheodrys_aestivus',           # 19
    'pantherophis_alleghaniensis',  # 20
    'pantherophis_emoryi',          # 21
    'pantherophis_guttatus',        # 22
    'pantherophis_obsoletus',       # 23
    'pantherophis_spiloides',       # 24
    'pantherophis_vulpinus',        # 25
    'pituophis_catenifer',          # 26
    'rhinocheilus_lecontei',        # 27
    'storeria_dekayi',              # 28
    'storeria_occipitomaculata',    # 29
    'thamnophis_elegans',           # 30
    'thamnophis_marcianus',         # 31
    'thamnophis_proximus',          # 32
    'thamnophis_radix',             # 33
    'thamnophis_sirtalis',          # 34
]

def procesar_imagen_ia(archivo_imagen):
    """ Función auxiliar compartida para predecir la especie con la IA """
    img = Image.open(archivo_imagen).convert('RGB')
    img = img.resize((224, 224))

    img_array = np.array(img).astype("float32")
    img_array = np.expand_dims(img_array, axis=0)

    # Ejecutamos la predicción directamente (la normalización ya está dentro del modelo)
    predicciones = model_serpientes.predict(img_array)
    indice_predicho = np.argmax(predicciones[0])
    porcentaje_confianza = float(predicciones[0][indice_predicho]) * 100

    return indice_predicho, porcentaje_confianza

# ======= VISTA NUEVA: INTERFAZ WEB (Para cargar desde el navegador) =======
def escaner_web(request):
    contexto = {}
    
    if request.method == 'POST' and request.FILES.get('foto'):
        try:
            archivo_imagen = request.FILES['foto']
            
            # Ejecutamos la predicción usando la función compartida
            indice_predicho, porcentaje_confianza = procesar_imagen_ia(archivo_imagen)
            contexto['modelo_confianza'] = f"{porcentaje_confianza:.2f}%"

            if porcentaje_confianza < UMBRAL_CONFIANZA_MINIMA:
                # La IA no está lo suficientemente segura: probablemente no es
                # una serpiente, o la foto está borrosa / mal encuadrada / con poca luz.
                contexto['no_reconocida'] = True
            else:
                nombre_carpeta = CLASES_SERPIENTES[indice_predicho]

                # Buscar la información en la base de datos
                try:
                    especie_info = EspecieSerpiente.objects.get(id_clase=indice_predicho)
                    contexto['especie'] = especie_info
                except EspecieSerpiente.DoesNotExist:
                    # Si la BD no tiene el registro, mandamos lo que sabemos de la IA
                    contexto['nota'] = f"La IA predijo '{nombre_carpeta}' (Clase {indice_predicho}), pero no hay datos guardados en Django aún."
                
        except Exception as e:
            contexto['error'] = f"Error al procesar la imagen: {str(e)}"
            
    return render(request, 'escaner.html', contexto)


# ======= VISTA ORIGINAL: API REST (Para la App Móvil o Curl) =======
@csrf_exempt 
def escanear_serpiente(request):
    if request.method == 'POST' and request.FILES.get('foto'):
        try:
            archivo_imagen = request.FILES['foto']
            
            # Ejecutamos la predicción usando la función compartida
            indice_predicho, porcentaje_confianza = procesar_imagen_ia(archivo_imagen)

            if porcentaje_confianza < UMBRAL_CONFIANZA_MINIMA:
                data_respuesta = {
                    'status': 'no_reconocida',
                    'modelo_confianza': f"{porcentaje_confianza:.2f}%",
                    'mensaje': 'Imagen no reconocida o poco clara. Intenta con una foto más nítida, bien iluminada y donde la serpiente ocupe la mayor parte del encuadre.'
                }
                return JsonResponse(data_respuesta, safe=False)

            nombre_carpeta = CLASES_SERPIENTES[indice_predicho]

            try:
                especie_info = EspecieSerpiente.objects.get(id_clase=indice_predicho)
                
                data_respuesta = {
                    'status': 'success',
                    'modelo_confianza': f"{porcentaje_confianza:.2f}%",
                    'nombre_cientifico': especie_info.nombre_cientifico,
                    'nombre_comun': especie_info.nombre_comun,
                    'rango_geografico': especie_info.rango_geografico,
                    'es_venenosa': especie_info.es_venenosa,
                    'nivel_peligrosidad': especie_info.nivel_peligrosidad,
                    'colores': especie_info.colores_principales,
                    'patron': especie_info.patron_manchas,
                    'recomendaciones': especie_info.recomendaciones_seguridad,
                    'sintomas': especie_info.sintomas_mordedura
                }
            except EspecieSerpiente.DoesNotExist:
                data_respuesta = {
                    'status': 'partial_success',
                    'modelo_confianza': f"{porcentaje_confianza:.2f}%",
                    'clase_id': indice_predicho,
                    'nombre_carpeta_dataset': nombre_carpeta,
                    'nota': 'Especie identificada por IA, pero sin datos guardados en Django aún.'
                }
                
            return JsonResponse(data_respuesta, safe=False)
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Método no permitido o falta la foto.'}, status=400)


# ======= VISTA NUEVA: CATÁLOGO DE ESPECIES (con filtros) =======
def listado_especies(request):
    especies = EspecieSerpiente.objects.all().order_by('nombre_comun')

    query = request.GET.get('q', '').strip()
    color = request.GET.get('color', '').strip()
    patron = request.GET.get('patron', '').strip()
    peligrosidad = request.GET.get('peligrosidad', '').strip()
    venenosa = request.GET.get('venenosa', '').strip()

    if query:
        especies = especies.filter(
            Q(nombre_comun__icontains=query) | Q(nombre_cientifico__icontains=query)
        )
    if color:
        especies = especies.filter(colores_principales__icontains=color)
    if patron:
        especies = especies.filter(patron_manchas__icontains=patron)
    if peligrosidad:
        especies = especies.filter(nivel_peligrosidad=peligrosidad)
    if venenosa in ('si', 'no'):
        especies = especies.filter(es_venenosa=(venenosa == 'si'))

    # Construimos las opciones unicas de color/patron a partir de los datos reales,
    # ya que se guardan como texto libre separado por comas.
    colores_set, patrones_set = set(), set()
    for e in EspecieSerpiente.objects.all():
        for c in e.colores_principales.split(','):
            c = c.strip()
            if c:
                colores_set.add(c)
        for p in e.patron_manchas.split(','):
            p = p.strip()
            if p:
                patrones_set.add(p)

    contexto = {
        'especies': especies,
        'colores_disponibles': sorted(colores_set),
        'patrones_disponibles': sorted(patrones_set),
        'niveles_peligrosidad': EspecieSerpiente._meta.get_field('nivel_peligrosidad').choices,
        'filtros': {
            'q': query,
            'color': color,
            'patron': patron,
            'peligrosidad': peligrosidad,
            'venenosa': venenosa,
        },
    }
    return render(request, 'listado.html', contexto)


# ======= VISTA NUEVA: FICHA DE DETALLE DE UNA ESPECIE =======
def ficha_detalle(request, id_clase):
    especie = get_object_or_404(EspecieSerpiente, id_clase=id_clase)
    return render(request, 'ficha_detalle.html', {'especie': especie})
from openpyxl import load_workbook
from django.core.management.base import BaseCommand, CommandError
from mi_app.models import EspecieSerpiente


class Command(BaseCommand):
    help = "Carga o actualiza las especies de serpientes desde un archivo Excel (.xlsx)"

    def add_arguments(self, parser):
        parser.add_argument('ruta_excel', type=str)

    def handle(self, *args, **options):
        ruta = options['ruta_excel']

        try:
            wb = load_workbook(ruta, data_only=True)
        except FileNotFoundError:
            raise CommandError(f"No se encontró el archivo: {ruta}")

        ws = wb.active  # toma la primera hoja del libro

        # Mapeo de columnas por encabezado (fila 1), para no depender del orden
        encabezados = [str(c.value).strip() if c.value else '' for c in ws[1]]

        def idx(nombre_col):
            if nombre_col not in encabezados:
                raise CommandError(f"No se encontró la columna '{nombre_col}' en el Excel.")
            return encabezados.index(nombre_col)

        col = {
            'id': idx('ID'),
            'nombre_cientifico': idx('nombre_cientifico'),
            'nombre_comun': idx('nombre_comun'),
            'rango': idx('rango'),
            'colores': idx('colores'),
            'patron': idx('patron'),
            'escama': idx('escama'),
            'es_venenosa': idx('es_venenosa'),
            'nivel_peligrosidad': idx('nivel_peligrosidad'),
            'sintomas_mordedura': idx('sintomas_mordedura'),
            'recomendaciones_seguridad': idx('recomendaciones_seguridad'),
        }

        creados, actualizados, errores = 0, 0, []

        for fila in ws.iter_rows(min_row=2, values_only=True):
            if fila[col['id']] is None:
                continue  # fila vacía

            try:
                id_clase = int(fila[col['id']])
                es_venenosa_raw = fila[col['es_venenosa']]
                es_venenosa = str(es_venenosa_raw).strip().lower() in ('true', '1', 'si', 'sí', 'verdadero')

                obj, creado = EspecieSerpiente.objects.update_or_create(
                    id_clase=id_clase,
                    defaults={
                        'nombre_cientifico': fila[col['nombre_cientifico']],
                        'nombre_comun': fila[col['nombre_comun']],
                        'rango_geografico': fila[col['rango']],
                        'colores_principales': fila[col['colores']],
                        'patron_manchas': fila[col['patron']],
                        'tipo_escama': fila[col['escama']],
                        'es_venenosa': es_venenosa,
                        'nivel_peligrosidad': fila[col['nivel_peligrosidad']],
                        'sintomas_mordedura': fila[col['sintomas_mordedura']] or '',
                        'recomendaciones_seguridad': fila[col['recomendaciones_seguridad']] or '',
                    }
                )
                creados += creado
                actualizados += not creado
            except Exception as e:
                errores.append(f"Fila con ID={fila[col['id']]}: {e}")

        self.stdout.write(self.style.SUCCESS(
            f"Listo: {creados} especies creadas, {actualizados} actualizadas."
        ))
        if errores:
            self.stdout.write(self.style.ERROR(f"{len(errores)} filas con error:"))
            for err in errores:
                self.stdout.write(self.style.ERROR(f"  - {err}"))
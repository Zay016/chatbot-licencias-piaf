"""Capa de persistencia sobre planillas Excel (actuan como base de datos, tal
como habilita la consigna: 'esta puede ser por Ej. plantilla excel').

empleados.xlsx  -> padron y saldo de vacaciones (lectura y actualizacion de saldo).
solicitudes.xlsx -> historial de solicitudes (solo alta, nunca se borra: es la traza
                     que en el circuito manual (As-Is) no existia).
"""

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_EMPLEADOS = BASE_DIR / "datos" / "empleados.xlsx"
RUTA_SOLICITUDES = BASE_DIR / "datos" / "solicitudes.xlsx"

UMBRAL_APROBACION_GERENCIAL = 10  # dias; por encima de esto, G3 deriva a Gerencia


def _mismo_legajo(celda, legajo):
    # En la planilla el legajo puede estar cargado como numero (1001),
    # como texto ("1001") o como decimal (1001.0) si se pego desde otro lado.
    if celda is None:
        return False
    try:
        return int(float(str(celda).strip())) == int(legajo)
    except ValueError:
        return False


def _a_entero(valor):
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return 0


def obtener_empleado(legajo, ruta_empleados=None):
    """Devuelve un dict con los datos del empleado o None si el legajo no existe."""
    ruta_empleados = ruta_empleados or RUTA_EMPLEADOS
    wb = load_workbook(ruta_empleados, read_only=True)
    ws = wb.active
    try:
        for fila in ws.iter_rows(min_row=2, values_only=True):
            # Se leen solo las 4 primeras columnas: si alguien agrega columnas
            # (observaciones, mail, etc.) no se rompe
            legajo_fila, nombre, area, saldo = (tuple(fila) + (None,) * 4)[:4]
            if _mismo_legajo(legajo_fila, legajo):
                return {"legajo": int(legajo), "nombre": nombre, "area": area,
                        "saldo": _a_entero(saldo)}
        return None
    finally:
        wb.close()


def actualizar_saldo(legajo, nuevo_saldo, ruta_empleados=None):
    ruta_empleados = ruta_empleados or RUTA_EMPLEADOS
    wb = load_workbook(ruta_empleados)
    ws = wb.active
    for fila in ws.iter_rows(min_row=2):
        if _mismo_legajo(fila[0].value, legajo):
            fila[3].value = nuevo_saldo
            break
    wb.save(ruta_empleados)


def registrar_solicitud(legajo, fecha_inicio, dias, estado, ruta_solicitudes=None):
    """Agrega una fila al historial y devuelve el ID autoincremental asignado."""
    ruta_solicitudes = ruta_solicitudes or RUTA_SOLICITUDES
    wb = load_workbook(ruta_solicitudes)
    ws = wb.active
    # El ID es el mayor que haya + 1. No se usa max_row porque las filas vacias
    # con formato cuentan y harian saltar la numeracion.
    ids = [_a_entero(f[0]) for f in ws.iter_rows(min_row=2, values_only=True) if f and f[0] is not None]
    siguiente_id = max(ids, default=0) + 1
    ws.append([
        siguiente_id,
        legajo,
        fecha_inicio.strftime("%d/%m/%Y"),
        dias,
        estado,
        datetime.now().strftime("%d/%m/%Y %H:%M"),
    ])
    wb.save(ruta_solicitudes)
    return siguiente_id


def inicializar_planillas_si_no_existen():
    """Crea empleados.xlsx y solicitudes.xlsx vacios (solo encabezados) si faltan.
    El poblado con datos de ejemplo lo hace scripts/generar_datos_demo.py.
    """
    RUTA_EMPLEADOS.parent.mkdir(parents=True, exist_ok=True)

    if not RUTA_EMPLEADOS.exists():
        wb = Workbook()
        ws = wb.active
        ws.title = "Empleados"
        ws.append(["Legajo", "Nombre", "Area", "SaldoVacaciones"])
        wb.save(RUTA_EMPLEADOS)

    if not RUTA_SOLICITUDES.exists():
        wb2 = Workbook()
        ws2 = wb2.active
        ws2.title = "Solicitudes"
        ws2.append(["ID", "Legajo", "FechaInicio", "Dias", "Estado", "FechaSolicitud"])
        wb2.save(RUTA_SOLICITUDES)

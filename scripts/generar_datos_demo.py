"""Genera datos/empleados.xlsx y datos/solicitudes.xlsx con datos de ejemplo.

Correr una sola vez antes de la demo: python scripts/generar_datos_demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openpyxl import Workbook

from core.persistencia import RUTA_EMPLEADOS, RUTA_SOLICITUDES

EMPLEADOS_DEMO = [
    (1001, "Ana Gomez", "Administracion", 14),
    (1002, "Bruno Diaz", "Ventas", 8),
    (1003, "Carla Ruiz", "Logistica", 21),
    (1004, "Diego Sosa", "Deposito", 0),
    (1005, "Elena Paz", "Gerencia", 18),
]


def main():
    RUTA_EMPLEADOS.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "Empleados"
    ws.append(["Legajo", "Nombre", "Area", "SaldoVacaciones"])
    for fila in EMPLEADOS_DEMO:
        ws.append(list(fila))
    wb.save(RUTA_EMPLEADOS)
    print(f"Generado: {RUTA_EMPLEADOS}")

    wb2 = Workbook()
    ws2 = wb2.active
    ws2.title = "Solicitudes"
    ws2.append(["ID", "Legajo", "FechaInicio", "Dias", "Estado", "FechaSolicitud"])
    wb2.save(RUTA_SOLICITUDES)
    print(f"Generado: {RUTA_SOLICITUDES}")


if __name__ == "__main__":
    main()

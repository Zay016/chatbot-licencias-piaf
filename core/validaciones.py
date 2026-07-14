"""Validaciones de entrada del usuario (soporte del 'camino infeliz').

Cada funcion devuelve una tupla (ok: bool, valor_o_error).
Se separan del motor para poder testearlas de forma aislada (ver tests/test_motor.py)
y para que la Tabla 3 del informe (pruebas del camino infeliz) tenga un mapeo directo
a estas funciones.
"""

from datetime import datetime


def validar_legajo(texto):
    texto = texto.strip()
    if not texto.isdigit():
        return False, "legajo_invalido"
    return True, int(texto)


def validar_fecha(texto):
    texto = texto.strip()
    try:
        fecha = datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        return False, "fecha_invalida"
    if fecha < datetime.now().date():
        return False, "fecha_pasado"
    return True, fecha


def validar_dias(texto, saldo_disponible):
    texto = texto.strip()
    if not texto.isdigit() or int(texto) <= 0:
        return False, "dias_invalidos"
    dias = int(texto)
    if dias > saldo_disponible:
        return False, "saldo_insuficiente"
    return True, dias


def validar_confirmacion(texto):
    texto = texto.strip().lower()
    if texto in ("si", "sí", "s"):
        return True, "confirma_si"
    if texto in ("no", "n"):
        return True, "confirma_no"
    return False, "confirma_ambigua"

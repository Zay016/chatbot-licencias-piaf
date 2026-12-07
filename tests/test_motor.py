"""Cobertura del camino feliz y del camino infeliz (Tabla 3 del informe).

Cada test aisla su propio par de planillas Excel en un directorio temporal,
para no depender ni pisar datos/empleados.xlsx real.
"""

from datetime import date, timedelta

import pytest
from openpyxl import Workbook

from core import persistencia
from core.motor import MotorConversacional

MANANA = (date.today() + timedelta(days=1)).strftime("%d/%m/%Y")
AYER = (date.today() - timedelta(days=1)).strftime("%d/%m/%Y")


@pytest.fixture
def motor(tmp_path, monkeypatch):
    ruta_empleados = tmp_path / "empleados.xlsx"
    ruta_solicitudes = tmp_path / "solicitudes.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.append(["Legajo", "Nombre", "Area", "SaldoVacaciones"])
    ws.append([1001, "Ana Gomez", "Administracion", 14])
    ws.append([1004, "Diego Sosa", "Deposito", 0])
    wb.save(ruta_empleados)

    wb2 = Workbook()
    ws2 = wb2.active
    ws2.append(["ID", "Legajo", "FechaInicio", "Dias", "Estado", "FechaSolicitud"])
    wb2.save(ruta_solicitudes)

    monkeypatch.setattr(persistencia, "RUTA_EMPLEADOS", ruta_empleados)
    monkeypatch.setattr(persistencia, "RUTA_SOLICITUDES", ruta_solicitudes)

    return MotorConversacional()


def _decir(motor, texto, usuario="u1"):
    return motor.procesar_mensaje(usuario, texto)


# --------------------------------------------------------------------- #
# Camino feliz
# --------------------------------------------------------------------- #
def test_flujo_completo_aprobacion_automatica(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    _decir(motor, "5")
    respuestas = _decir(motor, "si")
    assert any("registrada con exito" in r for r in respuestas)
    assert any("Nuevo saldo: 9" in r for r in respuestas)


def test_flujo_mas_de_10_dias_va_a_gerencia(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    respuestas = _decir(motor, "12")
    assert any("aprobacion gerencial" in r for r in respuestas)


# --------------------------------------------------------------------- #
# Camino infeliz (Tabla 3 del informe, casos 1 a 8)
# --------------------------------------------------------------------- #
def test_legajo_no_numerico(motor):
    _decir(motor, "/start")
    respuestas = _decir(motor, "abc")
    assert "debe ser un numero" in respuestas[0]


def test_legajo_inexistente(motor):
    _decir(motor, "/start")
    respuestas = _decir(motor, "9999")
    assert "No encontramos ese legajo" in respuestas[0]


def test_fecha_mal_formada(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    respuestas = _decir(motor, "32/13/2026")
    assert "invalido" in respuestas[0]


def test_fecha_en_el_pasado(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    respuestas = _decir(motor, AYER)
    assert "anterior a hoy" in respuestas[0]


def test_dias_no_numericos(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    respuestas = _decir(motor, "diez")
    assert "cantidad valida" in respuestas[0]


def test_dias_supera_saldo(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    respuestas = _decir(motor, "999")
    assert "Saldo insuficiente" in respuestas[0]


def test_confirmacion_ambigua(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    _decir(motor, "3")
    respuestas = _decir(motor, "quizas")
    assert "No entendi" in respuestas[0]


def test_cancelar_en_cualquier_paso(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    respuestas = _decir(motor, "/cancelar")
    assert "cancelado" in respuestas[0]


def test_saldo_cero_corta_apenas_ingresa_el_legajo(motor):
    _decir(motor, "/start")
    respuestas = _decir(motor, "1004")
    assert "No tenes dias de vacaciones disponibles" in respuestas[0]
    # vuelve al inicio: lo siguiente que escriba no se toma como fecha
    assert "/start" in _decir(motor, MANANA)[0]


def test_start_con_nombre_del_bot(motor):
    respuestas = _decir(motor, "/start@PiafLicenciasBot")
    assert any("numero de legajo" in r for r in respuestas)


def test_confirmar_no_cancela_y_no_registra(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    _decir(motor, "3")
    respuestas = _decir(motor, "no")
    assert "cancelada" in respuestas[0]
    assert persistencia.obtener_empleado(1001)["saldo"] == 14


def test_mas_de_10_dias_no_descuenta_saldo_hasta_que_apruebe_gerencia(motor):
    _decir(motor, "/start")
    _decir(motor, "1001")
    _decir(motor, MANANA)
    _decir(motor, "12")
    respuestas = _decir(motor, "si")
    assert any("espera de aprobacion" in r for r in respuestas)
    assert persistencia.obtener_empleado(1001)["saldo"] == 14


def test_dos_usuarios_no_se_mezclan(motor):
    _decir(motor, "/start", usuario="a")
    _decir(motor, "1001", usuario="a")
    respuestas = _decir(motor, "1001", usuario="b")
    assert "/start" in respuestas[0]

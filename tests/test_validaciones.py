from datetime import date, timedelta

from core import validaciones


def test_legajo():
    assert validaciones.validar_legajo(" 1001 ") == (True, 1001)
    assert validaciones.validar_legajo("10a1") == (False, "legajo_invalido")
    assert validaciones.validar_legajo("") == (False, "legajo_invalido")


def test_fecha():
    hoy = date.today()
    assert validaciones.validar_fecha(hoy.strftime("%d/%m/%Y")) == (True, hoy)
    assert validaciones.validar_fecha("31/02/2027") == (False, "fecha_invalida")
    assert validaciones.validar_fecha("2027-01-10") == (False, "fecha_invalida")
    ayer = (hoy - timedelta(days=1)).strftime("%d/%m/%Y")
    assert validaciones.validar_fecha(ayer) == (False, "fecha_pasado")


def test_dias():
    assert validaciones.validar_dias("5", 14) == (True, 5)
    assert validaciones.validar_dias("14", 14) == (True, 14)
    assert validaciones.validar_dias("15", 14) == (False, "saldo_insuficiente")
    assert validaciones.validar_dias("0", 14) == (False, "dias_invalidos")
    assert validaciones.validar_dias("-3", 14) == (False, "dias_invalidos")
    assert validaciones.validar_dias("2.5", 14) == (False, "dias_invalidos")


def test_confirmacion():
    for si in ("si", "SI", "Sí", " s "):
        assert validaciones.validar_confirmacion(si) == (True, "confirma_si")
    for no in ("no", "NO", "n"):
        assert validaciones.validar_confirmacion(no) == (True, "confirma_no")
    assert validaciones.validar_confirmacion("capaz") == (False, "confirma_ambigua")

import re
from pathlib import Path

from core.estados import ESTADOS_FINALES, TRANSICIONES, Estado
from core import validaciones

MOTOR = (Path(__file__).resolve().parents[1] / "core" / "motor.py").read_text(encoding="utf-8")


def test_todo_estado_no_final_tiene_transiciones():
    for estado in Estado:
        if estado not in ESTADOS_FINALES:
            assert estado in TRANSICIONES, estado


def test_los_errores_de_validacion_son_eventos_de_la_tabla():
    eventos = {e for t in TRANSICIONES.values() for e in t}
    errores = {"legajo_invalido", "fecha_invalida", "fecha_pasado",
               "dias_invalidos", "saldo_insuficiente", "confirma_ambigua"}
    assert errores <= eventos
    # y son exactamente los que devuelven las validaciones
    fuente = Path(validaciones.__file__).read_text(encoding="utf-8")
    assert set(re.findall(r'return False, "(\w+)"', fuente)) == errores


def test_el_motor_no_asigna_estados_a_mano():
    # Solo _avanzar y _reiniciar tocan sesion["estado"]
    asignaciones = re.findall(r'sesion\["estado"\]\s*=', MOTOR)
    assert len(asignaciones) == 2

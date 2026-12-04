"""Definicion de la maquina de estados del proceso de licencias.

Cada estado representa un paso del flujo BPMN To-Be (diagramas en el informe).
La tabla TRANSICIONES dice, para cada estado, a que estado se pasa segun el
resultado de la validacion. El motor la usa para moverse entre estados, asi
que el codigo y el diagrama quedan alineados 1 a 1.
"""

from enum import Enum, auto


class Estado(Enum):
    INICIO = auto()
    ESPERA_LEGAJO = auto()
    ESPERA_FECHA = auto()
    ESPERA_DIAS = auto()
    ESPERA_CONFIRMACION = auto()
    FIN_REGISTRADA = auto()
    FIN_CANCELADA = auto()


# estado -> {evento: estado_siguiente}
# motor.py avanza SIEMPRE a traves de esta tabla (MotorConversacional._avanzar),
# y es la misma que se documenta en el informe (Tabla "Maquina de estados").
TRANSICIONES = {
    Estado.INICIO: {
        "start": Estado.ESPERA_LEGAJO,
    },
    Estado.ESPERA_LEGAJO: {
        "legajo_valido": Estado.ESPERA_FECHA,
        "legajo_invalido": Estado.ESPERA_LEGAJO,      # camino infeliz: reintenta
        "legajo_inexistente": Estado.ESPERA_LEGAJO,   # camino infeliz: reintenta
        "sin_saldo": Estado.FIN_CANCELADA,            # no tiene dias disponibles
    },
    Estado.ESPERA_FECHA: {
        "fecha_valida": Estado.ESPERA_DIAS,
        "fecha_invalida": Estado.ESPERA_FECHA,        # formato incorrecto
        "fecha_pasado": Estado.ESPERA_FECHA,          # fecha anterior a hoy
    },
    Estado.ESPERA_DIAS: {
        "dias_validos": Estado.ESPERA_CONFIRMACION,
        "dias_invalidos": Estado.ESPERA_DIAS,         # no numerico o <= 0
        "saldo_insuficiente": Estado.ESPERA_DIAS,     # supera el saldo disponible
    },
    Estado.ESPERA_CONFIRMACION: {
        "confirma_si": Estado.FIN_REGISTRADA,
        "confirma_no": Estado.FIN_CANCELADA,
        "confirma_ambigua": Estado.ESPERA_CONFIRMACION,
    },
}

# Los estados finales vuelven a INICIO para poder arrancar otra solicitud.
ESTADOS_FINALES = (Estado.FIN_REGISTRADA, Estado.FIN_CANCELADA)

# Disponible desde cualquier estado (rama global del BPMN "camino infeliz: abandono").
COMANDO_CANCELAR = "/cancelar"
COMANDO_AYUDA = "/ayuda"
COMANDO_START = "/start"

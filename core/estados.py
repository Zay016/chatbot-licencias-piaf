"""Definicion de la maquina de estados del proceso de licencias.

Cada estado representa un paso del flujo BPMN (ver diagramas/bpmn_to_be.png).
La tabla TRANSICIONES documenta, para cada estado, que entrada se espera
y a que estado siguiente se pasa segun el resultado de la validacion.
Esta tabla es la que se vuelca en el diccionario de datos del informe,
de forma que el codigo y el diagrama queden alineados 1 a 1.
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


# Documentacion declarativa de las transiciones (estado -> {evento: estado_siguiente}).
# motor.py consulta esta tabla real en tiempo de ejecucion: no es solo un comentario,
# es la fuente de verdad que despues se documenta en el informe (Tabla "Maquina de estados").
TRANSICIONES = {
    Estado.INICIO: {
        "start": Estado.ESPERA_LEGAJO,
    },
    Estado.ESPERA_LEGAJO: {
        "legajo_valido": Estado.ESPERA_FECHA,
        "legajo_invalido": Estado.ESPERA_LEGAJO,      # camino infeliz: reintenta
        "legajo_inexistente": Estado.ESPERA_LEGAJO,   # camino infeliz: reintenta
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

# Disponible desde cualquier estado (rama global del BPMN "camino infeliz: abandono").
COMANDO_CANCELAR = "/cancelar"
COMANDO_AYUDA = "/ayuda"
COMANDO_START = "/start"

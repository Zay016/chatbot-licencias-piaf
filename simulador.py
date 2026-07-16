"""Simulador de consola: corre sin conexion ni credenciales.

Usa exactamente el mismo core.motor.MotorConversacional que bot_telegram.py,
de forma que el modelo BPMN se traduzca una unica vez a codigo (requisito de
'arquitectura y stack tecnico' del informe).
"""

from core.motor import MotorConversacional

USUARIO_SIMULADO = "consola"


def main():
    motor = MotorConversacional()
    print("=" * 60)
    print("SIMULADOR - Asistente de Licencias - Proveeduria Piaf S.R.L.")
    print("Escribi /start para comenzar, /salir para terminar.")
    print("=" * 60)

    for linea in motor.procesar_mensaje(USUARIO_SIMULADO, ""):
        print(f"BOT > {linea}")

    while True:
        try:
            entrada = input("\nVOS > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBOT > Sesion finalizada.")
            break

        if entrada.lower() == "/salir":
            print("BOT > Hasta luego.")
            break

        for linea in motor.procesar_mensaje(USUARIO_SIMULADO, entrada):
            print(f"BOT > {linea}")


if __name__ == "__main__":
    main()

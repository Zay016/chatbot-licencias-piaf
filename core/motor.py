"""Motor conversacional, independiente de la plataforma.

Traduce 1 a 1 el diagrama BPMN To-Be del informe:
  - Carril "Sistema/Bot": cada tarea de servicio es un metodo _procesar_<estado>.
  - Gateways G1..G4: se resuelven con las funciones de core/validaciones.py.
  - Eventos de fin: Estado.FIN_REGISTRADA / Estado.FIN_CANCELADA.
  - Los cambios de estado pasan siempre por la tabla TRANSICIONES (core/estados.py).

Se instancia una sola vez y se llama a procesar_mensaje(usuario_id, texto) por
cada mensaje entrante. El estado de cada usuario se guarda en memoria (self._sesiones);
en un despliegue real esa memoria podria persistirse tambien en la planilla/DB.

Tanto simulador.py como bot_telegram.py usan esta misma clase: el modelo BPMN
se traduce una unica vez a codigo, tal como exige la consigna.
"""

from . import persistencia, validaciones
from .estados import (
    COMANDO_AYUDA,
    COMANDO_CANCELAR,
    COMANDO_START,
    ESTADOS_FINALES,
    TRANSICIONES,
    Estado,
)

LEGAJOS_EJEMPLO = "1001 a 1005"

AYUDA = (
    "Comandos disponibles:\n"
    "/start - Inicia una nueva solicitud de licencia.\n"
    "/cancelar - Cancela el proceso en curso.\n"
    f"/ayuda - Muestra esta ayuda y los legajos de ejemplo ({LEGAJOS_EJEMPLO})."
)


class MotorConversacional:
    def __init__(self):
        persistencia.inicializar_planillas_si_no_existen()
        self._sesiones = {}  # usuario_id -> {"estado": Estado, "datos": {...}}

    # ------------------------------------------------------------------ #
    # Transiciones
    # ------------------------------------------------------------------ #
    @staticmethod
    def _avanzar(sesion, evento):
        """Mueve la sesion al estado que indica TRANSICIONES para ese evento.
        Si el evento no esta previsto para el estado actual es un error de
        programacion (el codigo se desalineo del diagrama)."""
        actual = sesion["estado"]
        try:
            siguiente = TRANSICIONES[actual][evento]
        except KeyError:
            raise RuntimeError(f"Transicion no definida: {actual.name} --{evento}-->") from None
        if siguiente in ESTADOS_FINALES:
            sesion["datos"] = {}
            siguiente = Estado.INICIO
        sesion["estado"] = siguiente
        return siguiente

    @staticmethod
    def _reiniciar(sesion):
        sesion["estado"] = Estado.INICIO
        sesion["datos"] = {}

    # ------------------------------------------------------------------ #
    # API publica
    # ------------------------------------------------------------------ #
    def procesar_mensaje(self, usuario_id, texto):
        """Punto de entrada unico. Devuelve una lista de strings (uno por
        mensaje que el front-end debe mostrar, en orden)."""
        texto = (texto or "").strip()
        sesion = self._sesiones.setdefault(
            usuario_id, {"estado": Estado.INICIO, "datos": {}}
        )

        # En grupos Telegram manda "/start@NombreDelBot"
        comando = texto.lower().split("@", 1)[0] if texto.startswith("/") else texto.lower()
        if comando == COMANDO_AYUDA:
            return [AYUDA]
        if comando == COMANDO_CANCELAR:
            self._reiniciar(sesion)
            return ["Proceso cancelado. Escribi /start para comenzar de nuevo."]
        if comando == COMANDO_START:
            self._reiniciar(sesion)
            self._avanzar(sesion, "start")
            return [
                "Bienvenido/a al asistente de Licencias de Proveeduria Piaf S.R.L.",
                "Voy a ayudarte a registrar una solicitud de vacaciones.",
                "Por favor, ingresa tu numero de legajo (ej. 1001).",
            ]

        estado = sesion["estado"]
        if estado == Estado.INICIO:
            return [f"Escribi {COMANDO_START} para comenzar o {COMANDO_AYUDA} para ver los comandos."]
        if estado == Estado.ESPERA_LEGAJO:
            return self._procesar_espera_legajo(sesion, texto)
        if estado == Estado.ESPERA_FECHA:
            return self._procesar_espera_fecha(sesion, texto)
        if estado == Estado.ESPERA_DIAS:
            return self._procesar_espera_dias(sesion, texto)
        if estado == Estado.ESPERA_CONFIRMACION:
            return self._procesar_espera_confirmacion(sesion, texto)

        # Estado terminal inesperado: se reinicia de forma defensiva.
        self._reiniciar(sesion)
        return [f"Escribi {COMANDO_START} para iniciar una nueva solicitud."]

    # ------------------------------------------------------------------ #
    # Gateway G1: legajo existe?
    # ------------------------------------------------------------------ #
    def _procesar_espera_legajo(self, sesion, texto):
        ok, resultado = validaciones.validar_legajo(texto)
        if not ok:
            self._avanzar(sesion, "legajo_invalido")
            return ["El legajo debe ser un numero. Volve a intentarlo (ej. 1001)."]

        empleado = persistencia.obtener_empleado(resultado)
        if empleado is None:
            self._avanzar(sesion, "legajo_inexistente")
            return [
                f"No encontramos ese legajo. Probá con uno de ejemplo ({LEGAJOS_EJEMPLO}) "
                f"o escribi {COMANDO_CANCELAR} para salir."
            ]

        if empleado["saldo"] <= 0:
            self._avanzar(sesion, "sin_saldo")
            return [
                f"Hola {empleado['nombre']}. No tenes dias de vacaciones disponibles "
                "(saldo: 0), asi que no se puede registrar una solicitud.",
                "Si pensas que es un error, consultalo con Administracion.",
            ]

        sesion["datos"]["empleado"] = empleado
        self._avanzar(sesion, "legajo_valido")
        return [
            f"Hola {empleado['nombre']} (Area: {empleado['area']}).",
            f"Tu saldo disponible es de {empleado['saldo']} dias.",
            "Ingresa la fecha de inicio de tu licencia con formato DD/MM/AAAA.",
        ]

    # ------------------------------------------------------------------ #
    # Gateway: fecha valida y futura?
    # ------------------------------------------------------------------ #
    def _procesar_espera_fecha(self, sesion, texto):
        ok, resultado = validaciones.validar_fecha(texto)
        if not ok:
            self._avanzar(sesion, resultado)
            if resultado == "fecha_pasado":
                return ["La fecha no puede ser anterior a hoy. Ingresa una fecha futura (DD/MM/AAAA)."]
            return ["Formato de fecha invalido. Usa DD/MM/AAAA (ej. 20/07/2026)."]

        sesion["datos"]["fecha_inicio"] = resultado
        self._avanzar(sesion, "fecha_valida")
        return ["Perfecto. Ahora indica cuantos dias deseas tomarte (numero entero)."]

    # ------------------------------------------------------------------ #
    # Gateway G2: saldo suficiente?
    # ------------------------------------------------------------------ #
    def _procesar_espera_dias(self, sesion, texto):
        saldo = sesion["datos"]["empleado"]["saldo"]
        ok, resultado = validaciones.validar_dias(texto, saldo)
        if not ok:
            self._avanzar(sesion, resultado)
            if resultado == "saldo_insuficiente":
                return [f"Saldo insuficiente (disponible: {saldo} dias). Ingresa un numero menor."]
            return ["Ingresa una cantidad valida de dias (numero entero mayor a 0)."]

        sesion["datos"]["dias"] = resultado
        self._avanzar(sesion, "dias_validos")

        # Gateway G3: mas de 10 dias? -> aprobacion gerencial vs automatica.
        supera_umbral = resultado > persistencia.UMBRAL_APROBACION_GERENCIAL
        sesion["datos"]["requiere_gerencia"] = supera_umbral
        aviso = (
            "La solicitud quedara PENDIENTE de aprobacion gerencial "
            f"(supera los {persistencia.UMBRAL_APROBACION_GERENCIAL} dias)."
            if supera_umbral
            else "La solicitud se aprobara automaticamente."
        )

        empleado = sesion["datos"]["empleado"]
        return [
            aviso,
            "Resumen de tu solicitud:",
            f"- Empleado: {empleado['nombre']} (legajo {empleado['legajo']})",
            f"- Inicio: {sesion['datos']['fecha_inicio'].strftime('%d/%m/%Y')}",
            f"- Dias: {resultado}",
            "Confirmas la solicitud? (responde SI / NO)",
        ]

    # ------------------------------------------------------------------ #
    # Gateway G4: confirma?
    # ------------------------------------------------------------------ #
    def _procesar_espera_confirmacion(self, sesion, texto):
        ok, resultado = validaciones.validar_confirmacion(texto)
        if not ok:
            self._avanzar(sesion, resultado)
            return ["No entendi tu respuesta. Por favor responde SI o NO."]

        if resultado == "confirma_no":
            self._avanzar(sesion, "confirma_no")
            return [f"Solicitud cancelada por el usuario. Escribi {COMANDO_START} para otra solicitud."]

        # confirma_si: tarea de servicio -> registrar en BD y, si corresponde, descontar saldo.
        datos = sesion["datos"]
        empleado = datos["empleado"]
        requiere_gerencia = datos["requiere_gerencia"]
        estado_solicitud = "Pendiente de aprobacion gerencial" if requiere_gerencia else "Aprobada"

        solicitud_id = persistencia.registrar_solicitud(
            legajo=empleado["legajo"],
            fecha_inicio=datos["fecha_inicio"],
            dias=datos["dias"],
            estado=estado_solicitud,
        )

        mensajes = [f"Solicitud N.{solicitud_id} registrada con exito."]
        if requiere_gerencia:
            mensajes.append(
                "Quedo a la espera de aprobacion de Gerencia por superar los "
                f"{persistencia.UMBRAL_APROBACION_GERENCIAL} dias."
            )
        else:
            nuevo_saldo = empleado["saldo"] - datos["dias"]
            persistencia.actualizar_saldo(empleado["legajo"], nuevo_saldo)
            empleado["saldo"] = nuevo_saldo
            mensajes.append(f"Se descontaron {datos['dias']} dias. Nuevo saldo: {nuevo_saldo} dias.")

        mensajes.append(f"Gracias por usar el asistente. Escribi {COMANDO_START} para otra solicitud.")

        self._avanzar(sesion, "confirma_si")
        return mensajes

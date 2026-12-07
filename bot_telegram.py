"""Front-end Telegram: reutiliza core.motor.MotorConversacional.

El token NUNCA se hardcodea. Se lee de la variable de entorno TELEGRAM_BOT_TOKEN,
que puede venir de un archivo .env local (fuera de git, ver .gitignore) o de la
configuracion del servidor.
"""

import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from core.motor import MotorConversacional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

motor = None


async def _responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuario_id = str(update.effective_user.id)
    texto = update.message.text
    try:
        respuestas = motor.procesar_mensaje(usuario_id, texto)
    except Exception:
        # Si falla la planilla (abierta en Excel, borrada, etc.) el bot avisa
        # en vez de quedarse callado
        logger.exception("Error procesando el mensaje de %s", usuario_id)
        respuestas = ["Hubo un problema registrando los datos. Proba de nuevo en unos minutos."]
    for linea in respuestas:
        await update.message.reply_text(linea)


def main():
    load_dotenv()  # si hay un .env lo carga; si no, usa las variables del sistema
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit(
            "Falta la variable de entorno TELEGRAM_BOT_TOKEN. "
            "Defini un archivo .env (ver .env.example) o exportala en tu shell."
        )

    global motor
    motor = MotorConversacional()

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", _responder))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, _responder))
    app.add_handler(MessageHandler(filters.COMMAND, _responder))  # /cancelar, /ayuda

    logger.info("Bot de Telegram iniciado. Esperando mensajes...")
    app.run_polling()


if __name__ == "__main__":
    main()

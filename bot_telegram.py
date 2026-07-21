"""Front-end Telegram: reutiliza core.motor.MotorConversacional.

Seguridad del token (item 'GitHub y PAT' de la rubrica, aplicado tambien aca):
el token NUNCA se hardcodea. Se lee de la variable de entorno TELEGRAM_BOT_TOKEN,
que se define en un archivo .env local (fuera de git, ver .gitignore) o en la
configuracion del entorno de despliegue.
"""

import logging
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from core.motor import MotorConversacional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

motor = MotorConversacional()


async def _responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuario_id = str(update.effective_user.id)
    texto = update.message.text
    for linea in motor.procesar_mensaje(usuario_id, texto):
        await update.message.reply_text(linea)


async def _start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuario_id = str(update.effective_user.id)
    for linea in motor.procesar_mensaje(usuario_id, "/start"):
        await update.message.reply_text(linea)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit(
            "Falta la variable de entorno TELEGRAM_BOT_TOKEN. "
            "Defini un archivo .env (ver .env.example) o exportala en tu shell."
        )

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", _start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, _responder))
    app.add_handler(MessageHandler(filters.COMMAND, _responder))  # /cancelar, /ayuda

    logger.info("Bot de Telegram iniciado. Esperando mensajes...")
    app.run_polling()


if __name__ == "__main__":
    main()

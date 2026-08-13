import asyncio
import logging
import os

import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

from app.analysis.gemma_service import preguntar_sobre_obra
from app.models import Obra
from bot.services import departamento_desde_ubicacion, normalizar_departamento, obras_por_departamento

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [[KeyboardButton("Compartir ubicación", request_location=True)]]
    await update.message.reply_text(
        "Soy Vigía Público. Comparte tu ubicación para identificar tu departamento y mostrar obras "
        "registradas allí. La ubicación se consulta en OpenStreetMap y no se almacena. También puedes "
        "escribir /departamento Lima.",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True),
    )


async def enviar_obras(update, context, departamento):
    flask_app = context.application.bot_data["flask_app"]
    with flask_app.app_context():
        obras = obras_por_departamento(departamento)
        context.user_data["obra_ids"] = [obra.id for obra in obras]
        context.user_data["departamento"] = departamento
        for obra in obras:
            avance = f"{obra.avance_ejecutado}%" if obra.avance_ejecutado is not None else "No registrado"
            text = f"""{obra.nombre}
CUI: {obra.cui or 'No registrado'} · INFOBRAS: {obra.codigo_infobras}
Estado: {obra.estado} · Avance: {avance}
{obra.departamento}, {obra.provincia or 'provincia no registrada'}, {obra.distrito or 'distrito no registrado'}"""
            await update.effective_message.reply_text(
                text,
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("Seleccionar y preguntar", callback_data=f"obra:{obra.id}")]]
                ),
            )
        if not obras:
            await update.effective_message.reply_text(f"No encontré obras registradas para {departamento}.")


async def location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    loc = update.message.location
    try:
        departamento = await asyncio.to_thread(departamento_desde_ubicacion, loc.latitude, loc.longitude)
        if not departamento:
            await update.message.reply_text(
                "No pude identificar el departamento. Prueba escribiendo /departamento Lima."
            )
            return
        await update.message.reply_text(f"Ubicación identificada: {departamento}. Estas son tres obras registradas:")
        await enviar_obras(update, context, departamento)
    except requests.RequestException:
        logging.exception("No se pudo resolver el departamento")
        await update.message.reply_text(
            "El servicio de ubicación no respondió. Usa /departamento seguido del nombre, por ejemplo /departamento Lima."
        )
    except Exception:
        logging.exception("Error consultando obras")
        await update.message.reply_text("No fue posible consultar las obras en este momento.")


async def departamento_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    departamento = normalizar_departamento(" ".join(context.args))
    if not departamento:
        await update.message.reply_text("Indica un departamento válido, por ejemplo: /departamento Arequipa")
        return
    await enviar_obras(update, context, departamento)


async def select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    obra_id = int(query.data.split(":")[1])
    if obra_id not in context.user_data.get("obra_ids", []):
        return
    context.user_data["obra_id"] = obra_id
    flask_app = context.application.bot_data["flask_app"]
    with flask_app.app_context():
        from app.extensions import db
        obra = db.session.get(Obra, obra_id)
        await query.message.reply_text(
            f"""Seleccionaste: {obra.nombre}
Entidad: {obra.entidad}
Presupuesto: {obra.presupuesto_actualizado or 'No registrado'}
Escribe una pregunta. Gemma responderá solo con los datos registrados (máximo 500 caracteres)."""
        )


def _responder_en_contexto(flask_app, obra_id, pregunta):
    with flask_app.app_context():
        from app.extensions import db
        obra = db.session.get(Obra, obra_id)
        if obra is None:
            return "La obra seleccionada ya no está disponible."
        return preguntar_sobre_obra(obra, pregunta)


async def question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    obra_id = context.user_data.get("obra_id")
    if not obra_id:
        await update.message.reply_text("Primero comparte tu ubicación o usa /departamento y selecciona una obra.")
        return
    pregunta = update.message.text.strip()
    if len(pregunta) > 500:
        await update.message.reply_text("La pregunta no puede superar 500 caracteres.")
        return
    try:
        flask_app = context.application.bot_data["flask_app"]
        respuesta = await asyncio.to_thread(_responder_en_contexto, flask_app, obra_id, pregunta)
        await update.message.reply_text(
            f"""{respuesta}

Respuesta orientativa de Gemma limitada a INFOBRAS; verifica la fuente oficial."""
        )
    except Exception:
        logging.exception("Error respondiendo con Gemma")
        await update.message.reply_text("No pude responder en este momento.")


async def log_telegram_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Error procesando actualización de Telegram", exc_info=context.error)


def create_telegram_application(flask_app, token=None):
    token = token or flask_app.config.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Falta TELEGRAM_BOT_TOKEN.")
    application = Application.builder().token(token).build()
    application.bot_data["flask_app"] = flask_app
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("departamento", departamento_command))
    application.add_handler(MessageHandler(filters.LOCATION, location))
    application.add_handler(CallbackQueryHandler(select, pattern=r"^obra:\d+$"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, question))
    application.add_error_handler(log_telegram_error)
    return application


def main():
    if os.getenv("TELEGRAM_MODE", "").lower() != "polling":
        raise SystemExit("El polling local requiere TELEGRAM_MODE=polling.")
    from app import create_app

    flask_app = create_app()
    try:
        application = create_telegram_application(flask_app)
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

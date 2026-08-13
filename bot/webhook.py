import atexit
import asyncio
import hmac
import logging
import threading
from collections import deque

from flask import Blueprint, current_app, jsonify, request
from telegram import Update

from bot.main import create_telegram_application

bp = Blueprint("telegram_webhook", __name__)
logger = logging.getLogger(__name__)


class TelegramWebhookRuntime:
    """Mantiene una Application de Telegram y un event loop por proceso web."""

    def __init__(self, flask_app, max_seen_updates=4096):
        self.application = create_telegram_application(flask_app)
        self._loop = None
        self._thread = None
        self._startup_event = threading.Event()
        self._startup_error = None
        self._start_lock = threading.Lock()
        self._seen_lock = threading.Lock()
        self._seen_updates = set()
        self._seen_order = deque(maxlen=max_seen_updates)

    def _thread_main(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self.application.initialize())
            self._loop.run_until_complete(self.application.start())
        except Exception as exc:
            self._startup_error = exc
            logger.exception("No se pudo inicializar la aplicación de Telegram")
            self._startup_event.set()
            self._loop.close()
            return
        self._startup_event.set()
        self._loop.run_forever()

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        with self._start_lock:
            if self._thread and self._thread.is_alive():
                return
            self._startup_event.clear()
            self._startup_error = None
            self._thread = threading.Thread(
                target=self._thread_main, name="telegram-event-loop", daemon=True
            )
            self._thread.start()
        if not self._startup_event.wait(timeout=15):
            raise RuntimeError("La inicialización de Telegram excedió el tiempo permitido")
        if self._startup_error:
            raise RuntimeError("No se pudo inicializar Telegram") from self._startup_error

    def _mark_new(self, update_id):
        with self._seen_lock:
            if update_id in self._seen_updates:
                return False
            if len(self._seen_order) == self._seen_order.maxlen:
                self._seen_updates.discard(self._seen_order[0])
            self._seen_order.append(update_id)
            self._seen_updates.add(update_id)
            return True

    def enqueue(self, payload):
        update_id = payload.get("update_id")
        if not isinstance(update_id, int):
            raise ValueError("La actualización no contiene un update_id válido")
        if not self._mark_new(update_id):
            return False

        try:
            self.start()
            update = Update.de_json(payload, self.application.bot)
            future = asyncio.run_coroutine_threadsafe(
                self.application.update_queue.put(update), self._loop
            )
            future.result(timeout=5)
        except Exception:
            with self._seen_lock:
                self._seen_updates.discard(update_id)
                try:
                    self._seen_order.remove(update_id)
                except ValueError:
                    pass
            raise
        return True

    def shutdown(self):
        if not self._loop or not self._loop.is_running():
            return

        async def stop_application():
            await self.application.stop()
            await self.application.shutdown()

        try:
            asyncio.run_coroutine_threadsafe(stop_application(), self._loop).result(timeout=10)
            self._loop.call_soon_threadsafe(self._loop.stop)
        except Exception:
            logger.exception("No se pudo cerrar limpiamente la aplicación de Telegram")


def configure_telegram_webhook(app):
    if app.config.get("TELEGRAM_MODE") != "webhook":
        return
    if not app.config.get("TELEGRAM_BOT_TOKEN"):
        app.logger.info("Webhook de Telegram deshabilitado: falta TELEGRAM_BOT_TOKEN")
        return
    runtime = TelegramWebhookRuntime(app)
    app.extensions["telegram_webhook_runtime"] = runtime
    atexit.register(runtime.shutdown)


@bp.post("/telegram/webhook")
def telegram_webhook():
    expected_secret = current_app.config.get("TELEGRAM_WEBHOOK_SECRET")
    supplied_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not expected_secret or not hmac.compare_digest(expected_secret, supplied_secret):
        current_app.logger.warning("Webhook de Telegram rechazado por secreto inválido")
        return jsonify(error="No autorizado"), 401

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="JSON inválido"), 400

    runtime = current_app.extensions.get("telegram_webhook_runtime")
    if runtime is None:
        current_app.logger.error("Webhook de Telegram no configurado")
        return jsonify(error="Webhook no disponible"), 503

    try:
        processed = runtime.enqueue(payload)
        return jsonify(ok=True, duplicate=not processed), 200
    except ValueError as exc:
        current_app.logger.warning("Actualización de Telegram inválida: %s", exc)
        return jsonify(error="Actualización inválida"), 400
    except Exception:
        current_app.logger.exception("No se pudo encolar la actualización de Telegram")
        return jsonify(error="Error temporal"), 500

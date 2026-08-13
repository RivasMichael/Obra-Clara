import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from telegram import Update

from bot.main import create_telegram_application, location, select, start


SECRET_HEADER = {"X-Telegram-Bot-Api-Secret-Token": "test-webhook-secret"}


class FakeRuntime:
    def __init__(self, error=None):
        self.error = error
        self.update_ids = set()
        self.payloads = []

    def enqueue(self, payload):
        if self.error:
            raise self.error
        if payload["update_id"] in self.update_ids:
            return False
        self.update_ids.add(payload["update_id"])
        self.payloads.append(payload)
        return True


def message_update(update_id=1, **message_fields):
    message = {
        "message_id": update_id,
        "date": 1_700_000_000,
        "chat": {"id": 10, "type": "private"},
        "from": {"id": 20, "is_bot": False, "first_name": "Usuario"},
    }
    message.update(message_fields)
    return {"update_id": update_id, "message": message}


def test_start_update_replies_with_location_button(app):
    update = SimpleNamespace(message=SimpleNamespace(reply_text=AsyncMock()))
    context = SimpleNamespace(user_data={"obra_id": 9})

    asyncio.run(start(update, context))

    update.message.reply_text.assert_awaited_once()
    assert context.user_data == {}
    markup = update.message.reply_text.await_args.kwargs["reply_markup"]
    assert markup.keyboard[0][0].request_location is True


def test_location_update_resolves_department_and_sends_works(app, mocker):
    reply = AsyncMock()
    message = SimpleNamespace(
        location=SimpleNamespace(latitude=-12.04, longitude=-77.03), reply_text=reply
    )
    update = SimpleNamespace(message=message, effective_message=message)
    telegram_app = SimpleNamespace(bot_data={"flask_app": app})
    context = SimpleNamespace(user_data={}, application=telegram_app)
    mocker.patch("bot.main.departamento_desde_ubicacion", return_value="LIMA")

    asyncio.run(location(update, context))

    assert reply.await_count >= 2
    assert context.user_data["departamento"] == "LIMA"
    assert len(context.user_data["obra_ids"]) <= 3


def test_callback_obra_123_matches_registered_handler(app):
    application = create_telegram_application(app, token="123456:TEST_TOKEN")
    payload = {
        "update_id": 5,
        "callback_query": {
            "id": "callback-id",
            "from": {"id": 20, "is_bot": False, "first_name": "Usuario"},
            "chat_instance": "instance",
            "data": "obra:123",
        },
    }
    update = Update.de_json(payload, application.bot)
    callback_handler = application.handlers[0][3]

    assert callback_handler.check_update(update)


def test_select_callback_keeps_existing_functionality(app):
    query = SimpleNamespace(
        data="obra:1", answer=AsyncMock(), message=SimpleNamespace(reply_text=AsyncMock())
    )
    update = SimpleNamespace(callback_query=query)
    context = SimpleNamespace(
        user_data={"obra_ids": [1]}, application=SimpleNamespace(bot_data={"flask_app": app})
    )

    asyncio.run(select(update, context))

    assert context.user_data["obra_id"] == 1
    query.answer.assert_awaited_once()
    query.message.reply_text.assert_awaited_once()


def test_webhook_rejects_invalid_secret(client):
    response = client.post(
        "/telegram/webhook",
        json=message_update(text="/start"),
        headers={"X-Telegram-Bot-Api-Secret-Token": "incorrecto"},
    )
    assert response.status_code == 401


def test_webhook_accepts_start_location_and_callback(client, app):
    runtime = FakeRuntime()
    app.extensions["telegram_webhook_runtime"] = runtime
    updates = [
        message_update(11, text="/start", entities=[{"type": "bot_command", "offset": 0, "length": 6}]),
        message_update(12, location={"latitude": -12.04, "longitude": -77.03}),
        {
            "update_id": 13,
            "callback_query": {
                "id": "callback-id",
                "from": {"id": 20, "is_bot": False, "first_name": "Usuario"},
                "chat_instance": "instance",
                "data": "obra:123",
            },
        },
    ]

    for payload in updates:
        response = client.post("/telegram/webhook", json=payload, headers=SECRET_HEADER)
        assert response.status_code == 200
    assert runtime.payloads == updates


def test_duplicate_update_is_not_processed_twice(client, app):
    runtime = FakeRuntime()
    app.extensions["telegram_webhook_runtime"] = runtime
    payload = message_update(21, text="/start")

    first = client.post("/telegram/webhook", json=payload, headers=SECRET_HEADER)
    second = client.post("/telegram/webhook", json=payload, headers=SECRET_HEADER)

    assert first.json == {"duplicate": False, "ok": True}
    assert second.json == {"duplicate": True, "ok": True}
    assert len(runtime.payloads) == 1


def test_webhook_survives_controlled_handler_error(client, app):
    runtime = FakeRuntime()
    runtime.handler_error = RuntimeError("fallo controlado ya gestionado por Application")
    app.extensions["telegram_webhook_runtime"] = runtime

    response = client.post(
        "/telegram/webhook", json=message_update(31, text="/start"), headers=SECRET_HEADER
    )

    assert response.status_code == 200
    assert response.json == {"duplicate": False, "ok": True}
    assert client.get("/").status_code == 200

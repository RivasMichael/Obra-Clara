import argparse
import os
import sys

import requests


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise SystemExit(f"Falta la variable {name}.")
    return value


def telegram_request(method, token, **payload):
    response = requests.post(
        f"https://api.telegram.org/bot{token}/{method}", json=payload, timeout=20
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram rechazó {method}: {data.get('description', 'sin detalle')}")
    return data


def main():
    parser = argparse.ArgumentParser(description="Registra o consulta el webhook de Telegram.")
    parser.add_argument(
        "action", choices=("set", "info"), nargs="?", default="info",
        help="set registra el webhook; info consulta su estado (predeterminado).",
    )
    args = parser.parse_args()
    token = required_env("TELEGRAM_BOT_TOKEN")

    try:
        if args.action == "set":
            result = telegram_request(
                "setWebhook",
                token,
                url=required_env("TELEGRAM_WEBHOOK_URL"),
                secret_token=required_env("TELEGRAM_WEBHOOK_SECRET"),
                allowed_updates=["message", "callback_query"],
                drop_pending_updates=False,
            )
            print(result.get("description", "Webhook registrado."))
        info = telegram_request("getWebhookInfo", token)["result"]
        print(f"URL: {info.get('url') or '(sin registrar)'}")
        print(f"Actualizaciones pendientes: {info.get('pending_update_count', 0)}")
        print(f"Último error: {info.get('last_error_message') or '(ninguno)'}")
    except (requests.RequestException, RuntimeError) as exc:
        print(f"Error al comunicarse con Telegram: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()

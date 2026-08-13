import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-solo-desarrollo-cambiar")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GEMMA_API_KEY = os.getenv("GEMMA_API_KEY")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_MODE = os.getenv("TELEGRAM_MODE", "webhook").lower()
    TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET")
    TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")
    GEMMA_API_URL = os.getenv(
        "GEMMA_API_URL",
        "https://generativelanguage.googleapis.com/v1beta/models/gemma-4-26b-a4b-it:generateContent",
    )
    USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "true").lower() in {"1", "true", "yes"}
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or f"sqlite:///{BASE_DIR / 'instance' / 'obraclara.db'}"
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    MAX_CONTENT_LENGTH = 32 * 1024


class TestConfig(Config):
    TESTING = True
    GEMMA_API_KEY = None
    TELEGRAM_BOT_TOKEN = None
    TELEGRAM_MODE = "webhook"
    TELEGRAM_WEBHOOK_SECRET = "test-webhook-secret"
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    USE_MOCK_DATA = True

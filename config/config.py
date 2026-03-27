import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Central application settings for local demo and optional integrations."""

    APP_NAME = "Sanjeevani AI"
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'sanjeevani.db'}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    SOS_CONTACT = os.getenv("SOS_CONTACT", "+91-0000000000")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "")
    ALERT_TARGET_NUMBER = os.getenv("ALERT_TARGET_NUMBER", SOS_CONTACT)
    SPEECH_PROVIDER = os.getenv("SPEECH_PROVIDER", "browser")
    DEFAULT_REMINDER_PROMPT = "Namaste. Did you take your medicine?"

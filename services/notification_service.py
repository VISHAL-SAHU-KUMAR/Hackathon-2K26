from config.config import Config


def send_alert_notification(alert: dict) -> dict:
    """Send alerts through Twilio when configured, otherwise return a console-style result."""

    if not (
        Config.TWILIO_ACCOUNT_SID
        and Config.TWILIO_AUTH_TOKEN
        and Config.TWILIO_FROM_NUMBER
        and Config.ALERT_TARGET_NUMBER
    ):
        return {
            "success": True,
            "channel": "console",
            "message": f"Notification prepared for alert '{alert['title']}'.",
        }

    try:
        from twilio.rest import Client

        client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=f"{alert['title']}: {alert['message']}",
            from_=Config.TWILIO_FROM_NUMBER,
            to=Config.ALERT_TARGET_NUMBER,
        )
        return {"success": True, "channel": "twilio", "sid": message.sid}
    except Exception as exc:  # pragma: no cover - optional integration path
        return {"success": False, "channel": "twilio", "message": str(exc)}

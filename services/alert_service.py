from database.db import db
from database.models import Alert
from services.notification_service import send_alert_notification
from utils.constants import EMERGENCY_SYMPTOMS


def create_alert(
    user_id: int,
    alert_type: str,
    title: str,
    message: str,
    severity: str = "medium",
    should_notify: bool = False,
) -> Alert:
    """Persist an alert and optionally fan it out to notification providers."""

    alert = Alert(
        user_id=user_id,
        alert_type=alert_type,
        title=title,
        message=message,
        severity=severity,
    )
    db.session.add(alert)
    db.session.flush()

    if should_notify:
        send_alert_notification(alert.to_dict())

    return alert


def generate_status_alerts(latest_log: dict | None, missed_streak: int = 0) -> list[str]:
    """Summarize the latest patient condition for the caregiver dashboard."""

    if not latest_log:
        return ["No health logs recorded yet for this patient."]

    alerts = []
    symptoms = latest_log.get("symptoms", "").lower()

    if latest_log.get("risk_score", 0) >= 70:
        alerts.append("High health risk detected. Review the patient immediately.")

    if latest_log.get("adherence_score", 100) < 60 or missed_streak >= 2:
        alerts.append("Medication adherence is dropping. Follow up with the patient.")

    if any(symptom in symptoms for symptom in EMERGENCY_SYMPTOMS):
        alerts.append("Emergency symptoms detected. Escalate care immediately.")

    if not alerts:
        alerts.append("Patient status is currently stable.")

    return alerts

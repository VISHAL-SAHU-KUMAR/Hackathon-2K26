from werkzeug.security import generate_password_hash

from database.db import db
from database.models import Alert, HealthLog, Medication, User


def seed_demo_data() -> None:
    """Insert a small default dataset so the hackathon demo works immediately."""

    if User.query.first():
        return

    caregiver = User(
        full_name="Priya Caregiver",
        email="caregiver@sanjeevani.ai",
        password=generate_password_hash("demo1234"),
        role="caregiver",
        phone="+91-9000000001",
    )
    patient = User(
        full_name="Sharma Ji",
        email="patient@sanjeevani.ai",
        password=generate_password_hash("demo1234"),
        role="patient",
        phone="+91-9000000002",
        preferred_language="hi-IN",
    )

    db.session.add_all([caregiver, patient])
    db.session.flush()

    medication = Medication(
        user_id=patient.id,
        name="Metformin",
        dosage="500 mg",
        frequency="Twice daily",
        reminder_time="08:00",
        instructions="Take after breakfast.",
    )
    log = HealthLog(
        user_id=patient.id,
        symptoms="mild cough, fatigue",
        adherence_score=88,
        mood="stable",
        notes="Morning walk completed.",
        temperature_f=98.6,
        bp_systolic=128,
        bp_diastolic=82,
        sugar_level=138,
        risk_level="low",
        risk_score=22,
    )
    alert = Alert(
        user_id=patient.id,
        alert_type="reminder",
        title="Morning reminder due",
        message="Metformin reminder is scheduled for 08:00.",
        severity="low",
    )

    db.session.add_all([medication, log, alert])
    db.session.commit()

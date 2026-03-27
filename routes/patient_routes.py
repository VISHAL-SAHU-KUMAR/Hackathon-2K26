from datetime import datetime

from flask import Blueprint, jsonify, request

from database.db import db
from database.models import Alert, HealthLog, Medication, MedicationConfirmation, SOSEvent, User
from services.ai_engine import AIEngine
from services.alert_service import create_alert
from services.reminder_service import build_medication_reminders, build_voice_prompt, calculate_missed_streak
from services.speech_to_text import detect_confirmation_intent
from utils.helpers import coerce_float, coerce_int, parse_payload, split_symptoms


patient_bp = Blueprint("patient", __name__)
ai_engine = AIEngine()


@patient_bp.get("/patient/profile/<int:user_id>")
def profile(user_id: int):
    """Return a single patient profile."""

    user = User.query.get_or_404(user_id)
    return jsonify({"success": True, "user": user.to_dict()})


def _confirmation_history(medication_id: int) -> list[dict]:
    """Load medication confirmations in descending order for streak checks."""

    confirmations = (
        MedicationConfirmation.query.filter_by(medication_id=medication_id)
        .order_by(MedicationConfirmation.confirmed_at.desc())
        .all()
    )
    return [item.to_dict() for item in confirmations]


@patient_bp.post("/add_medication")
@patient_bp.post("/patient/medications")
def add_medication():
    """Create a medication schedule and seed an initial reminder alert."""

    payload = parse_payload(
        request,
        required_fields=["user_id", "name", "dosage", "frequency", "reminder_time"],
    )
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    user_id = coerce_int(payload["data"]["user_id"])
    medication = Medication(
        user_id=user_id,
        name=payload["data"]["name"],
        dosage=payload["data"]["dosage"],
        frequency=payload["data"]["frequency"],
        reminder_time=payload["data"]["reminder_time"],
        instructions=payload["data"].get("instructions", ""),
    )
    db.session.add(medication)
    db.session.flush()

    create_alert(
        user_id=user_id,
        alert_type="reminder",
        title="Medication reminder created",
        message=f"{medication.name} is scheduled for {medication.reminder_time}.",
        severity="low",
    )
    db.session.commit()

    return jsonify(
        {
            "success": True,
            "medication": medication.to_dict(),
            "voice_prompt": build_voice_prompt(medication.name, medication.reminder_time),
        }
    ), 201


@patient_bp.get("/patient/medications")
def get_medications():
    """List medications and reminder cards for a patient."""

    user_id = request.args.get("user_id", type=int)
    query = Medication.query.filter_by(user_id=user_id) if user_id else Medication.query
    medications_list = [item.to_dict() for item in query.order_by(Medication.created_at.desc()).all()]
    return jsonify(
        {
            "success": True,
            "medications": medications_list,
            "reminders": build_medication_reminders(medications_list),
        }
    )


@patient_bp.post("/confirm_medication")
def confirm_medication():
    """Record whether the patient took a medication dose by button or voice."""

    payload = parse_payload(request, required_fields=["user_id", "medication_id"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    user_id = coerce_int(payload["data"]["user_id"])
    medication_id = coerce_int(payload["data"]["medication_id"])
    voice_text = payload["data"].get("voice_text", "")
    status = payload["data"].get("status", "")
    status = status or detect_confirmation_intent(voice_text)

    if status not in {"taken", "missed"}:
        return jsonify({"success": False, "message": "Status must be 'taken' or 'missed'."}), 400

    medication = Medication.query.get_or_404(medication_id)
    confirmation = MedicationConfirmation(
        user_id=user_id,
        medication_id=medication_id,
        status=status,
        confirmation_mode="voice" if voice_text else "button",
        voice_text=voice_text,
        scheduled_for=datetime.utcnow(),
        confirmed_at=datetime.utcnow(),
    )
    db.session.add(confirmation)
    db.session.flush()

    history = _confirmation_history(medication_id)
    missed_streak = calculate_missed_streak(history)
    adherence_history = [
        log.adherence_score
        for log in HealthLog.query.filter_by(user_id=user_id)
        .order_by(HealthLog.logged_at.desc())
        .limit(7)
        .all()
    ]
    prediction = ai_engine.predict_adherence_risk(
        adherence_history=adherence_history,
        missed_doses=sum(1 for item in history if item["status"] == "missed"),
        missed_streak=missed_streak,
        confirmations_today=len(history),
    )

    if status == "missed":
        create_alert(
            user_id=user_id,
            alert_type="missed_dose",
            title="Dose missed",
            message=f"{medication.name} was marked as missed. Current streak: {missed_streak}.",
            severity="high" if missed_streak >= 2 else "medium",
            should_notify=missed_streak >= 2,
        )

    db.session.commit()
    return jsonify(
        {
            "success": True,
            "confirmation": confirmation.to_dict(),
            "missed_streak": missed_streak,
            "adherence_prediction": prediction,
        }
    )


@patient_bp.post("/add_symptoms")
def add_symptoms():
    """Store a daily symptom and vitals entry, then create alerts for risky states."""

    payload = parse_payload(request, required_fields=["user_id", "symptoms"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    user_id = coerce_int(payload["data"]["user_id"])
    symptoms = split_symptoms(payload["data"]["symptoms"])
    missed_streak = coerce_int(payload["data"].get("missed_streak"), 0) or 0
    vitals = {
        "temperature_f": coerce_float(payload["data"].get("temperature_f")),
        "bp_systolic": coerce_int(payload["data"].get("bp_systolic")),
        "bp_diastolic": coerce_int(payload["data"].get("bp_diastolic")),
        "sugar_level": coerce_float(payload["data"].get("sugar_level")),
    }
    analysis = ai_engine.analyze_symptoms(symptoms, vitals=vitals, missed_streak=missed_streak)

    log = HealthLog(
        user_id=user_id,
        symptoms=", ".join(symptoms),
        adherence_score=coerce_float(payload["data"].get("adherence_score"), 100) or 100,
        mood=payload["data"].get("mood", "stable"),
        notes=payload["data"].get("notes", ""),
        temperature_f=vitals["temperature_f"],
        bp_systolic=vitals["bp_systolic"],
        bp_diastolic=vitals["bp_diastolic"],
        sugar_level=vitals["sugar_level"],
        risk_level=analysis["risk_level"],
        risk_score=analysis["risk_score"],
    )
    db.session.add(log)
    db.session.flush()

    if analysis["risk_level"] in {"medium", "high"}:
        create_alert(
            user_id=user_id,
            alert_type="health_risk",
            title=f"{analysis['risk_level'].title()} health risk detected",
            message=analysis["action"],
            severity="high" if analysis["risk_level"] == "high" else "medium",
            should_notify=analysis["risk_level"] == "high",
        )

    db.session.commit()
    return jsonify({"success": True, "log": log.to_dict(), "analysis": analysis}), 201


@patient_bp.get("/get_alerts")
def get_alerts():
    """Return recent alerts for the selected patient."""

    user_id = request.args.get("user_id", type=int)
    query = Alert.query.filter_by(user_id=user_id) if user_id else Alert.query
    alerts = [item.to_dict() for item in query.order_by(Alert.created_at.desc()).limit(20).all()]
    return jsonify({"success": True, "alerts": alerts})


@patient_bp.post("/sos")
def trigger_sos():
    """Trigger an SOS event with optional map coordinates."""

    payload = parse_payload(request, required_fields=["user_id"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    user_id = coerce_int(payload["data"]["user_id"])
    sos_event = SOSEvent(
        user_id=user_id,
        latitude=coerce_float(payload["data"].get("latitude")),
        longitude=coerce_float(payload["data"].get("longitude")),
        address=payload["data"].get("address", ""),
        note=payload["data"].get("note", "Emergency support requested."),
    )
    db.session.add(sos_event)
    db.session.flush()

    create_alert(
        user_id=user_id,
        alert_type="sos",
        title="SOS triggered",
        message="Emergency assistance requested by the patient.",
        severity="high",
        should_notify=True,
    )
    db.session.commit()

    return jsonify({"success": True, "sos_event": sos_event.to_dict()}), 201

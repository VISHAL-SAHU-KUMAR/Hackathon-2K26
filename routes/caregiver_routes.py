from flask import Blueprint, jsonify

from database.models import Alert, HealthLog, Medication, MedicationConfirmation, SOSEvent, User
from services.alert_service import generate_status_alerts
from services.reminder_service import calculate_missed_streak


caregiver_bp = Blueprint("caregiver", __name__, url_prefix="/caregiver")


@caregiver_bp.get("/patients")
def patients():
    """List all registered patient accounts."""

    patients_list = User.query.filter_by(role="patient").order_by(User.full_name.asc()).all()
    return jsonify({"success": True, "patients": [patient.to_dict() for patient in patients_list]})


@caregiver_bp.get("/dashboard/<int:patient_id>")
@caregiver_bp.get("/dashboard-data/<int:patient_id>")
def dashboard(patient_id: int):
    """Assemble a caregiver-friendly view of patient meds, risk, and alerts."""

    patient = User.query.get_or_404(patient_id)
    medications = Medication.query.filter_by(user_id=patient_id).all()
    confirmations = (
        MedicationConfirmation.query.filter_by(user_id=patient_id)
        .order_by(MedicationConfirmation.confirmed_at.desc())
        .limit(10)
        .all()
    )
    latest_log = (
        HealthLog.query.filter_by(user_id=patient_id)
        .order_by(HealthLog.logged_at.desc())
        .first()
    )
    alerts = Alert.query.filter_by(user_id=patient_id).order_by(Alert.created_at.desc()).limit(10).all()
    sos_events = SOSEvent.query.filter_by(user_id=patient_id).order_by(SOSEvent.triggered_at.desc()).all()
    missed_streak = calculate_missed_streak([item.to_dict() for item in confirmations])

    return jsonify(
        {
            "success": True,
            "patient": patient.to_dict(),
            "medications": [medication.to_dict() for medication in medications],
            "confirmations": [item.to_dict() for item in confirmations],
            "latest_log": latest_log.to_dict() if latest_log else None,
            "alerts": [item.to_dict() for item in alerts],
            "status_summary": generate_status_alerts(
                latest_log.to_dict() if latest_log else None,
                missed_streak=missed_streak,
            ),
            "missed_streak": missed_streak,
            "sos_events": [item.to_dict() for item in sos_events],
        }
    )

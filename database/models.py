from datetime import datetime

from database.db import db


class User(db.Model):
    """Application users for patients, caregivers, and admins."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="patient")
    phone = db.Column(db.String(30), default="", nullable=False)
    preferred_language = db.Column(db.String(20), default="en-IN", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    medications = db.relationship("Medication", backref="user", lazy=True)
    health_logs = db.relationship("HealthLog", backref="user", lazy=True)
    confirmations = db.relationship("MedicationConfirmation", backref="user", lazy=True)
    alerts = db.relationship("Alert", backref="user", lazy=True)
    sos_events = db.relationship("SOSEvent", backref="user", lazy=True)

    def to_dict(self) -> dict:
        """Serialize the user for API responses."""

        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "phone": self.phone,
            "preferred_language": self.preferred_language,
            "created_at": self.created_at.isoformat(),
        }


class Medication(db.Model):
    """Medication schedules assigned to patients."""

    __tablename__ = "medications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    dosage = db.Column(db.String(80), nullable=False)
    frequency = db.Column(db.String(80), nullable=False)
    reminder_time = db.Column(db.String(20), nullable=False)
    instructions = db.Column(db.String(255), default="", nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    confirmations = db.relationship("MedicationConfirmation", backref="medication", lazy=True)

    def to_dict(self) -> dict:
        """Serialize medication data for the elderly app and dashboard."""

        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "dosage": self.dosage,
            "frequency": self.frequency,
            "reminder_time": self.reminder_time,
            "instructions": self.instructions,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }


class HealthLog(db.Model):
    """Daily health updates and AI-scored vitals."""

    __tablename__ = "health_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    symptoms = db.Column(db.Text, nullable=False)
    adherence_score = db.Column(db.Float, default=100, nullable=False)
    mood = db.Column(db.String(40), default="stable", nullable=False)
    notes = db.Column(db.Text, default="", nullable=False)
    temperature_f = db.Column(db.Float, nullable=True)
    bp_systolic = db.Column(db.Integer, nullable=True)
    bp_diastolic = db.Column(db.Integer, nullable=True)
    sugar_level = db.Column(db.Float, nullable=True)
    risk_level = db.Column(db.String(20), default="low", nullable=False)
    risk_score = db.Column(db.Float, default=0, nullable=False)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        """Serialize health log data for the caregiver dashboard."""

        return {
            "id": self.id,
            "user_id": self.user_id,
            "symptoms": self.symptoms,
            "adherence_score": self.adherence_score,
            "mood": self.mood,
            "notes": self.notes,
            "temperature_f": self.temperature_f,
            "bp_systolic": self.bp_systolic,
            "bp_diastolic": self.bp_diastolic,
            "sugar_level": self.sugar_level,
            "risk_level": self.risk_level,
            "risk_score": self.risk_score,
            "logged_at": self.logged_at.isoformat(),
        }


class MedicationConfirmation(db.Model):
    """Track whether a scheduled dose was taken or missed."""

    __tablename__ = "medication_confirmations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey("medications.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    confirmation_mode = db.Column(db.String(30), nullable=False, default="button")
    voice_text = db.Column(db.String(255), default="", nullable=False)
    scheduled_for = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    confirmed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        """Serialize confirmation history for streak calculations and tables."""

        return {
            "id": self.id,
            "user_id": self.user_id,
            "medication_id": self.medication_id,
            "status": self.status,
            "confirmation_mode": self.confirmation_mode,
            "voice_text": self.voice_text,
            "scheduled_for": self.scheduled_for.isoformat(),
            "confirmed_at": self.confirmed_at.isoformat(),
        }


class Alert(db.Model):
    """Alerts raised by missed doses, AI risk, or SOS events."""

    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    alert_type = db.Column(db.String(40), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), nullable=False, default="medium")
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        """Serialize alert records for the dashboard and alert list."""

        return {
            "id": self.id,
            "user_id": self.user_id,
            "alert_type": self.alert_type,
            "title": self.title,
            "message": self.message,
            "severity": self.severity,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }


class SOSEvent(db.Model):
    """Emergency events triggered by the elderly user."""

    __tablename__ = "sos_events"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.String(255), default="", nullable=False)
    note = db.Column(db.Text, default="", nullable=False)
    status = db.Column(db.String(30), default="triggered", nullable=False)
    triggered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        """Serialize SOS records for the caregiver timeline."""

        return {
            "id": self.id,
            "user_id": self.user_id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address,
            "note": self.note,
            "status": self.status,
            "triggered_at": self.triggered_at.isoformat(),
        }

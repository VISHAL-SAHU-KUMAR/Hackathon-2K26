from flask import Blueprint, jsonify, request

from services.ai_engine import AIEngine
from services.speech_to_text import detect_confirmation_intent, transcribe_audio
from services.text_to_speech import synthesize_speech
from utils.helpers import coerce_float, coerce_int, parse_payload, split_symptoms


ai_bp = Blueprint("ai", __name__, url_prefix="/ai")
ai_engine = AIEngine()


@ai_bp.post("/symptom-check")
def symptom_check():
    """Analyze incoming symptoms and vitals without writing them to the database."""

    payload = parse_payload(request, required_fields=["symptoms"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    symptoms = split_symptoms(payload["data"]["symptoms"])
    vitals = {
        "temperature_f": coerce_float(payload["data"].get("temperature_f")),
        "bp_systolic": coerce_int(payload["data"].get("bp_systolic")),
        "bp_diastolic": coerce_int(payload["data"].get("bp_diastolic")),
        "sugar_level": coerce_float(payload["data"].get("sugar_level")),
    }
    result = ai_engine.analyze_symptoms(
        symptoms,
        vitals=vitals,
        missed_streak=coerce_int(payload["data"].get("missed_streak"), 0) or 0,
    )

    return jsonify({"success": True, "analysis": result})


@ai_bp.post("/adherence-risk")
def adherence_risk():
    """Predict adherence risk for caregiver monitoring and alerting."""

    payload = parse_payload(request)
    history = payload["data"].get("adherence_history", [])
    missed_doses = coerce_int(payload["data"].get("missed_doses"), 0) or 0
    missed_streak = coerce_int(payload["data"].get("missed_streak"), 0) or 0
    confirmations_today = coerce_int(payload["data"].get("confirmations_today"), 0) or 0

    return jsonify(
        {
            "success": True,
            "prediction": ai_engine.predict_adherence_risk(
                history,
                missed_doses,
                missed_streak=missed_streak,
                confirmations_today=confirmations_today,
            ),
        }
    )


@ai_bp.post("/voice/transcribe")
def voice_transcribe():
    """Accept a demo text transcript or local file path for speech input."""

    payload = parse_payload(request)
    text = payload["data"].get("text", "")
    file_path = payload["data"].get("file_path", "")
    provider = payload["data"].get("provider", "demo")

    if text:
        return jsonify({"success": True, "provider": provider, "text": text})

    if file_path:
        return jsonify(transcribe_audio(file_path, provider=provider))

    return jsonify({"success": False, "message": "Provide text or file_path."}), 400


@ai_bp.post("/voice/confirm-intent")
def voice_confirm_intent():
    """Normalize a voice reply into taken or missed medication status."""

    payload = parse_payload(request, required_fields=["text"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    intent = detect_confirmation_intent(payload["data"]["text"])
    if not intent:
        return jsonify({"success": False, "message": "Could not understand the voice confirmation."}), 422

    return jsonify({"success": True, "status": intent, "text": payload["data"]["text"]})


@ai_bp.post("/voice/reminder")
def voice_reminder():
    """Prepare a TTS reminder payload for the elderly interface."""

    payload = parse_payload(request, required_fields=["text"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    reminder = synthesize_speech(
        text=payload["data"]["text"],
        voice=payload["data"].get("voice", "calm"),
        language=payload["data"].get("language", "en-IN"),
    )
    return jsonify({"success": True, "reminder": reminder})

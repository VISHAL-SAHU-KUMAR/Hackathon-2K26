from datetime import datetime


def build_medication_reminders(medications: list[dict]) -> list[dict]:
    """Convert medication records into patient-facing reminder cards."""

    reminders = []
    for medication in medications:
        reminders.append(
            {
                "title": f"Take {medication['name']}",
                "time": medication["reminder_time"],
                "dosage": medication["dosage"],
                "frequency": medication["frequency"],
                "instructions": medication.get("instructions", "Take with water unless advised otherwise."),
            }
        )
    return reminders


def build_voice_prompt(medication_name: str, reminder_time: str) -> str:
    """Create a simple reminder line for TTS playback."""

    return (
        f"Namaste. It is {reminder_time}. "
        f"Did you take your {medication_name} medicine? Please say yes or no."
    )


def calculate_missed_streak(confirmations: list[dict]) -> int:
    """Count consecutive missed confirmations until the latest taken dose."""

    streak = 0
    for confirmation in confirmations:
        if confirmation["status"] == "taken":
            break
        streak += 1
    return streak


def due_today(reminder_time: str) -> bool:
    """Flag whether a reminder is for today in demo mode."""

    try:
        datetime.strptime(reminder_time, "%H:%M")
    except ValueError:
        return False
    return True

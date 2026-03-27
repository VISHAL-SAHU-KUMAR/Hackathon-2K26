from models.adherence_model import AdherenceModel
from models.symptom_model import SymptomModel


class AIEngine:
    """Application-facing AI wrapper for risk and adherence scoring."""

    def __init__(self) -> None:
        """Load lightweight rule-based and optional sklearn models."""

        self.symptom_model = SymptomModel()
        self.adherence_model = AdherenceModel()

    def analyze_symptoms(
        self,
        symptoms: list[str],
        vitals: dict | None = None,
        missed_streak: int = 0,
    ) -> dict:
        """Analyze symptoms and vitals for the current patient state."""

        return self.symptom_model.analyze(symptoms, vitals=vitals, missed_streak=missed_streak)

    def predict_adherence_risk(
        self,
        adherence_history: list[float],
        missed_doses: int,
        missed_streak: int = 0,
        confirmations_today: int = 0,
    ) -> dict:
        """Predict medication adherence risk using history and streak behavior."""

        if adherence_history:
            average_score = sum(float(score) for score in adherence_history) / len(adherence_history)
        else:
            average_score = max(0, 100 - (missed_doses * 12) - (missed_streak * 8))

        model_risk_score = self.adherence_model.predict_risk_score(
            missed_doses=missed_doses,
            missed_streak=missed_streak,
            confirmations_today=confirmations_today,
        )

        if average_score < 60 or missed_doses >= 3 or missed_streak >= 3:
            risk_level = "high"
            recommendation = "Increase caregiver follow-up and review reminder timing."
        elif average_score < 80 or missed_doses >= 1 or missed_streak >= 1:
            risk_level = "medium"
            recommendation = "Monitor adherence and send supportive reminders."
        else:
            risk_level = "low"
            recommendation = "Continue the current medication routine."

        return {
            "risk_level": risk_level,
            "average_score": round(average_score, 2),
            "risk_score": model_risk_score,
            "missed_doses": missed_doses,
            "missed_streak": missed_streak,
            "confirmations_today": confirmations_today,
            "recommendation": recommendation,
        }

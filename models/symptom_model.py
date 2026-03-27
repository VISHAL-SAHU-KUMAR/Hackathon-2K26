from utils.constants import EMERGENCY_SYMPTOMS, RISK_THRESHOLDS


class SymptomModel:
    """Rule-based symptom and vitals classifier for hackathon demos."""

    def analyze(
        self,
        symptoms: list[str],
        vitals: dict | None = None,
        missed_streak: int = 0,
    ) -> dict:
        """Classify a patient's current risk using symptoms, vitals, and adherence."""

        vitals = vitals or {}
        normalized = [symptom.strip().lower() for symptom in symptoms if symptom.strip()]
        matches = [symptom for symptom in normalized if symptom in EMERGENCY_SYMPTOMS]
        score = 10 + min(missed_streak * 8, 24)
        factors = []

        temperature = vitals.get("temperature_f")
        systolic = vitals.get("bp_systolic")
        diastolic = vitals.get("bp_diastolic")
        sugar = vitals.get("sugar_level")

        if matches:
            score += 40
            factors.append("Emergency symptom reported")

        if len(normalized) >= 3:
            score += 12
            factors.append("Multiple symptoms reported")

        if temperature is not None:
            if temperature >= RISK_THRESHOLDS["fever_high"]:
                score += 20
                factors.append("High fever")
            elif temperature >= RISK_THRESHOLDS["fever_moderate"]:
                score += 10
                factors.append("Mild fever")

        if systolic is not None and diastolic is not None:
            if (
                systolic >= RISK_THRESHOLDS["bp_systolic_high"]
                or diastolic >= RISK_THRESHOLDS["bp_diastolic_high"]
            ):
                score += 20
                factors.append("High blood pressure")
            elif (
                systolic >= RISK_THRESHOLDS["bp_systolic_moderate"]
                or diastolic >= RISK_THRESHOLDS["bp_diastolic_moderate"]
            ):
                score += 10
                factors.append("Elevated blood pressure")

        if sugar is not None:
            if sugar >= RISK_THRESHOLDS["sugar_high"] or sugar < RISK_THRESHOLDS["sugar_low"]:
                score += 20
                factors.append("Critical sugar level")
            elif sugar >= RISK_THRESHOLDS["sugar_moderate"]:
                score += 10
                factors.append("Elevated sugar level")

        score = max(0, min(100, score))
        risk_level = "low"
        action = "Continue medication routine, hydration, and daily monitoring."

        if score >= 70:
            risk_level = "high"
            action = "Seek urgent medical help and notify the caregiver immediately."
        elif score >= 35:
            risk_level = "medium"
            action = "Monitor closely, repeat vitals, and consult a doctor soon."

        return {
            "risk_level": risk_level,
            "risk_score": score,
            "action": action,
            "matched_symptoms": matches,
            "factors": factors or ["Stable readings"],
        }

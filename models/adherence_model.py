class AdherenceModel:
    """Optional sklearn-backed adherence scorer with safe fallback logic."""

    def __init__(self) -> None:
        """Train a tiny demo regressor when scikit-learn is available."""

        self.model = None

        try:
            from sklearn.linear_model import LinearRegression

            features = [
                [0, 0, 3],
                [1, 1, 2],
                [2, 2, 1],
                [3, 3, 0],
                [4, 4, 0],
            ]
            targets = [95, 80, 62, 40, 25]
            self.model = LinearRegression()
            self.model.fit(features, targets)
        except Exception:
            self.model = None

    def predict_risk_score(
        self,
        missed_doses: int,
        missed_streak: int,
        confirmations_today: int,
    ) -> float:
        """Predict adherence risk score on a 0 to 100 scale."""

        if self.model is not None:
            projected_adherence = self.model.predict(
                [[missed_doses, missed_streak, confirmations_today]]
            )[0]
            return max(0.0, min(100.0, round(100 - projected_adherence, 2)))

        score = (missed_doses * 15) + (missed_streak * 12) + max(0, 10 - (confirmations_today * 4))
        return max(0.0, min(100.0, round(score, 2)))

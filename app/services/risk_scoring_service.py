"""Risk scoring service."""

from typing import Any, Dict

from app.core.config import settings
from app.models.document import Document, RiskLevel


class RiskScoringService:
    """Service for calculating document risk scores."""

    @staticmethod
    def calculate_risk_score(
        analysis_results: Dict[str, Any],
        detected_anomalies: list[Dict[str, Any]],
        confidence: float = 0.0,
    ) -> tuple[int, RiskLevel, float]:
        """Calculate risk score based on analysis results."""
        base_score = 0

        # Factor 1: Anomaly count and severity
        anomaly_score = RiskScoringService._calculate_anomaly_score(detected_anomalies)
        base_score += anomaly_score * 0.4

        # Factor 2: Analysis check failures
        analysis_score = RiskScoringService._calculate_analysis_score(analysis_results)
        base_score += analysis_score * 0.3

        # Factor 3: Confidence level from detection
        base_score += confidence * 30

        # Ensure score is within bounds
        risk_score = int(min(100, max(0, base_score)))

        # Determine risk level
        risk_level = RiskScoringService._determine_risk_level(risk_score)

        return risk_score, risk_level, min(1.0, confidence + 0.1)

    @staticmethod
    def _calculate_anomaly_score(anomalies: list[Dict[str, Any]]) -> int:
        """Calculate score based on detected anomalies."""
        if not anomalies:
            return 0

        score = 0
        for anomaly in anomalies:
            severity = anomaly.get("severity", "low")
            confidence = anomaly.get("confidence", 0.5)

            severity_weight = {"low": 1.0, "medium": 1.5, "high": 2.0}
            score += 10 * severity_weight.get(severity, 1.0) * confidence

        return min(100, int(score))

    @staticmethod
    def _calculate_analysis_score(analysis_results: Dict[str, Any]) -> int:
        """Calculate score based on analysis checks."""
        if not analysis_results or "checks" not in analysis_results:
            return 0

        checks = analysis_results["checks"]
        score = 0
        check_count = 0

        for check_name, check_result in checks.items():
            if isinstance(check_result, dict):
                check_count += 1
                if check_result.get("is_anomaly"):
                    severity = check_result.get("severity", "low")
                    confidence = check_result.get("confidence", 0.5)
                    severity_weight = {"low": 5, "medium": 10, "high": 15}
                    score += severity_weight.get(severity, 5) * confidence

        # Normalize based on number of checks
        if check_count > 0:
            score = min(100, int(score * 2 / check_count))

        return score

    @staticmethod
    def _determine_risk_level(risk_score: int) -> RiskLevel:
        """Determine risk level based on score."""
        if risk_score >= settings.risk_score_high_threshold:
            return RiskLevel.HIGH
        elif risk_score >= settings.risk_score_medium_threshold:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW

    @staticmethod
    def get_risk_description(risk_level: RiskLevel) -> str:
        """Get description for risk level."""
        descriptions = {
            RiskLevel.LOW: "Document appears authentic with no significant anomalies detected.",
            RiskLevel.MEDIUM: "Document has some suspicious characteristics that warrant further review.",
            RiskLevel.HIGH: "Document shows strong indicators of possible forgery or manipulation.",
        }
        return descriptions.get(risk_level, "Unable to determine risk level.")

    @staticmethod
    def get_recommendation(risk_level: RiskLevel) -> str:
        """Get recommendation based on risk level."""
        recommendations = {
            RiskLevel.LOW: "Document can be accepted for processing. Routine verification recommended.",
            RiskLevel.MEDIUM: "Document requires manual verification and additional checks.",
            RiskLevel.HIGH: "Document should be rejected immediately. Investigate source and consider reporting.",
        }
        return recommendations.get(risk_level, "Unable to provide recommendation.")

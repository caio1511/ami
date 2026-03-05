from app.models.prediction import (
    AdherencePrediction,
    CombinedPrediction,
    DeteriorationDetection,
)

INTERVENTION_MATRIX = {
    ("low", "normal"): "none",
    ("low", "watch"): "none",
    ("low", "warning"): "reminder",
    ("low", "critical"): "reminder",
    ("medium", "normal"): "reminder",
    ("medium", "watch"): "reminder",
    ("medium", "warning"): "caregiver_alert",
    ("medium", "critical"): "clinician_flag",
    ("high", "normal"): "caregiver_alert",
    ("high", "watch"): "caregiver_alert",
    ("high", "warning"): "clinician_flag",
    ("high", "critical"): "clinician_flag",
}

INTERVENTION_LABELS = {
    "none": "No action required",
    "reminder": "Send personalized reminder to patient",
    "caregiver_alert": "Notify caregiver of adherence concern",
    "clinician_flag": "Flag for clinician review -- vitals and adherence warrant attention",
}


def determine_intervention(
    adherence: AdherencePrediction,
    deterioration: DeteriorationDetection,
    timestamp: str,
) -> CombinedPrediction:
    key = (adherence.risk_level, deterioration.alert_level)
    intervention = INTERVENTION_MATRIX.get(key, "reminder")
    reason = INTERVENTION_LABELS.get(intervention, "")

    return CombinedPrediction(
        adherence=adherence,
        deterioration=deterioration,
        intervention=intervention,
        intervention_reason=reason,
        timestamp=timestamp,
    )

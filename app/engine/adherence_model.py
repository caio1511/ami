from typing import List

from app.models.dispenser import DispenserEvent
from app.models.patient import PatientProfile
from app.models.prediction import AdherencePrediction


def predict_adherence(
    events: List[DispenserEvent],
    patient: PatientProfile,
) -> AdherencePrediction:
    """Rule-based adherence risk prediction from recent dispenser events."""
    if not events:
        return AdherencePrediction(
            risk_level="high",
            confidence=0.6,
            missed_doses_recent=0,
            regularity_score=0.0,
            reasoning="No dispenser data available.",
        )

    total = len(events)
    opened = [e for e in events if e.status == "opened"]
    missed = total - len(opened)
    regularity = len(opened) / total if total > 0 else 0.0

    history_factor = patient.adherence_history_pct / 100.0

    if missed == 0 and regularity > 0.9:
        risk = "low"
        base_confidence = 0.90
        reasoning = f"All {total} doses taken on time. Regularity {regularity:.0%}."
    elif missed <= 2 or 0.6 <= regularity <= 0.9:
        risk = "medium"
        base_confidence = 0.72
        reasoning = f"{missed} missed dose(s) out of {total}. Regularity {regularity:.0%}."
    else:
        risk = "high"
        base_confidence = 0.82
        reasoning = f"{missed} missed dose(s) out of {total}. Regularity {regularity:.0%}. Pattern indicates sustained non-adherence."

    if risk == "low" and history_factor > 0.85:
        confidence = min(0.98, base_confidence + 0.05)
    elif risk == "high" and history_factor < 0.65:
        confidence = min(0.98, base_confidence + 0.05)
    else:
        confidence = base_confidence

    return AdherencePrediction(
        risk_level=risk,
        confidence=round(confidence, 2),
        missed_doses_recent=missed,
        regularity_score=round(regularity, 2),
        reasoning=reasoning,
    )

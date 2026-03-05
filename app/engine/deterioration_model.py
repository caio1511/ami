from typing import List

from app.config import MedicationProfile
from app.models.patient import PatientProfile
from app.models.prediction import DeteriorationDetection
from app.models.vitals import VitalReading

SIGNAL_WEIGHTS = {"strong": 1.0, "moderate": 0.7, "subtle": 0.4}


def detect_deterioration(
    vitals: List[VitalReading],
    patient: PatientProfile,
    medication: MedicationProfile,
) -> DeteriorationDetection:
    """Rule-based health deterioration detection from vital sign deviations."""
    if not vitals:
        return DeteriorationDetection(
            anomaly_score=0.0,
            alert_level="normal",
            hr_deviation_pct=0.0,
            hrv_deviation_pct=0.0,
            spo2_deviation_pct=0.0,
            reasoning="No vital sign data available.",
        )

    recent = vitals[-8:] if len(vitals) >= 8 else vitals

    avg_hr = sum(v.resting_hr_bpm for v in recent) / len(recent)
    avg_hrv = sum(v.hrv_sdnn_ms for v in recent) / len(recent)
    avg_spo2 = sum(v.spo2_pct for v in recent) / len(recent)

    hr_dev = ((avg_hr - patient.baseline_hr) / patient.baseline_hr) * 100 if patient.baseline_hr else 0
    hrv_dev = ((patient.baseline_hrv - avg_hrv) / patient.baseline_hrv) * 100 if patient.baseline_hrv else 0
    spo2_dev = ((patient.baseline_spo2 - avg_spo2) / patient.baseline_spo2) * 100 if patient.baseline_spo2 else 0

    w = SIGNAL_WEIGHTS.get(medication.signal_strength, 0.5)

    hr_score = min(1.0, abs(hr_dev) / 15.0) * w
    hrv_score = min(1.0, abs(hrv_dev) / 30.0) * w
    spo2_score = min(1.0, abs(spo2_dev) / 3.0) * w

    anomaly = hr_score * 0.5 + hrv_score * 0.3 + spo2_score * 0.2

    if anomaly < 0.2:
        alert = "normal"
    elif anomaly < 0.5:
        alert = "watch"
    elif anomaly < 0.75:
        alert = "warning"
    else:
        alert = "critical"

    parts = []
    if hr_dev > 3:
        parts.append(f"HR elevated {hr_dev:+.1f}% from baseline")
    if hrv_dev > 5:
        parts.append(f"HRV decreased {hrv_dev:.1f}% from baseline")
    if spo2_dev > 1:
        parts.append(f"SpO2 dropped {spo2_dev:.1f}% from baseline")
    reasoning = ". ".join(parts) + "." if parts else "Vitals within normal range."

    return DeteriorationDetection(
        anomaly_score=round(anomaly, 3),
        alert_level=alert,
        hr_deviation_pct=round(hr_dev, 1),
        hrv_deviation_pct=round(hrv_dev, 1),
        spo2_deviation_pct=round(spo2_dev, 1),
        reasoning=reasoning,
    )

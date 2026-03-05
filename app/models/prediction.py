from dataclasses import dataclass


@dataclass
class AdherencePrediction:
    risk_level: str  # "low", "medium", "high"
    confidence: float
    missed_doses_recent: int
    regularity_score: float
    reasoning: str


@dataclass
class DeteriorationDetection:
    anomaly_score: float
    alert_level: str  # "normal", "watch", "warning", "critical"
    hr_deviation_pct: float
    hrv_deviation_pct: float
    spo2_deviation_pct: float
    reasoning: str


@dataclass
class CombinedPrediction:
    adherence: AdherencePrediction
    deterioration: DeteriorationDetection
    intervention: str  # "none", "reminder", "caregiver_alert", "clinician_flag"
    intervention_reason: str
    timestamp: str

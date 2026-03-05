from dataclasses import dataclass, field
from typing import List


@dataclass
class PatientProfile:
    id: str
    name: str
    age: int
    medication_key: str
    dosage_mg: float
    comorbidities: List[str]
    adherence_history_pct: float
    baseline_hr: float
    baseline_hrv: float
    baseline_spo2: float
    persona_description: str

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class MedicationProfile:
    name: str
    drug_class: str
    dose_range: Tuple[float, float]
    dose_unit: str
    frequency: str  # "1x_daily" or "2x_daily"
    hr_reduction_bpm: float
    hrv_increase_ms: float
    spo2_effect: float
    onset_hours: float
    washout_days: float
    signal_strength: str  # "strong", "moderate", "subtle"


MEDICATIONS: Dict[str, MedicationProfile] = {
    "metoprolol": MedicationProfile(
        name="Metoprolol",
        drug_class="Beta-blocker",
        dose_range=(50, 200),
        dose_unit="mg",
        frequency="2x_daily",
        hr_reduction_bpm=12.0,
        hrv_increase_ms=15.0,
        spo2_effect=0.0,
        onset_hours=2.0,
        washout_days=2.5,
        signal_strength="strong",
    ),
    "carvedilol": MedicationProfile(
        name="Carvedilol",
        drug_class="Non-selective Beta-blocker",
        dose_range=(6.25, 25),
        dose_unit="mg",
        frequency="2x_daily",
        hr_reduction_bpm=10.0,
        hrv_increase_ms=12.0,
        spo2_effect=0.0,
        onset_hours=2.0,
        washout_days=2.5,
        signal_strength="strong",
    ),
    "enalapril": MedicationProfile(
        name="Enalapril",
        drug_class="ACE Inhibitor",
        dose_range=(10, 40),
        dose_unit="mg",
        frequency="2x_daily",
        hr_reduction_bpm=3.0,
        hrv_increase_ms=8.0,
        spo2_effect=0.3,
        onset_hours=4.0,
        washout_days=3.0,
        signal_strength="moderate",
    ),
    "losartan": MedicationProfile(
        name="Losartan",
        drug_class="ARB",
        dose_range=(50, 100),
        dose_unit="mg",
        frequency="1x_daily",
        hr_reduction_bpm=2.0,
        hrv_increase_ms=6.0,
        spo2_effect=0.2,
        onset_hours=6.0,
        washout_days=3.0,
        signal_strength="moderate",
    ),
    "amlodipine": MedicationProfile(
        name="Amlodipine",
        drug_class="Calcium Channel Blocker",
        dose_range=(5, 10),
        dose_unit="mg",
        frequency="1x_daily",
        hr_reduction_bpm=2.0,
        hrv_increase_ms=3.0,
        spo2_effect=0.3,
        onset_hours=6.0,
        washout_days=4.0,
        signal_strength="subtle",
    ),
    "hydrochlorothiazide": MedicationProfile(
        name="Hydrochlorothiazide",
        drug_class="Thiazide Diuretic",
        dose_range=(12.5, 25),
        dose_unit="mg",
        frequency="1x_daily",
        hr_reduction_bpm=1.0,
        hrv_increase_ms=2.0,
        spo2_effect=0.5,
        onset_hours=4.0,
        washout_days=2.0,
        signal_strength="subtle",
    ),
}

SENIOR_VITALS_BASELINE = {
    "resting_hr_bpm": (62, 72),
    "hrv_sdnn_ms": (25, 50),
    "spo2_pct": (95.0, 98.0),
    "steps_daily": (2000, 6000),
    "sleep_hours": (5.5, 8.0),
}

SCENARIO_TIME_STEP_HOURS = 8

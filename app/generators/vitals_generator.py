import random
from datetime import datetime, timedelta
from typing import List

from app.config import MedicationProfile, SCENARIO_TIME_STEP_HOURS
from app.models.patient import PatientProfile
from app.models.vitals import VitalReading


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def generate_vitals_for_step(
    patient: PatientProfile,
    medication: MedicationProfile,
    start_time: datetime,
    consecutive_missed: int,
    scenario: str,
) -> List[VitalReading]:
    """Generate one VitalReading per hour for a single time step (8 hours)."""
    readings = []
    doses_per_day = 2 if medication.frequency == "2x_daily" else 1
    max_doses_for_washout = medication.washout_days * doses_per_day

    drift_factor = min(1.0, consecutive_missed / max_doses_for_washout) if max_doses_for_washout > 0 else 0.0

    if scenario == "bad_vitals":
        drift_factor = min(1.0, drift_factor * 1.5 + 0.4)

    for hour_offset in range(SCENARIO_TIME_STEP_HOURS):
        ts = start_time + timedelta(hours=hour_offset)

        hr_noise = random.gauss(0, 1.5)
        hrv_noise = random.gauss(0, 2.0)
        spo2_noise = random.gauss(0, 0.2)

        hr = patient.baseline_hr + medication.hr_reduction_bpm * drift_factor + hr_noise
        hrv = patient.baseline_hrv - medication.hrv_increase_ms * drift_factor + hrv_noise
        spo2 = patient.baseline_spo2 - medication.spo2_effect * drift_factor + spo2_noise

        if scenario == "bad_vitals":
            hr += random.gauss(0, 3.0)
            hrv -= abs(random.gauss(0, 4.0))
            spo2 -= abs(random.gauss(0, 0.5))

        hr = _clamp(hr, 45, 130)
        hrv = _clamp(hrv, 5, 80)
        spo2 = _clamp(spo2, 88, 100)

        hour_of_day = ts.hour
        if 0 <= hour_of_day < 6:
            steps = random.randint(0, 20)
        elif 6 <= hour_of_day < 9:
            steps = random.randint(100, 400)
        elif 9 <= hour_of_day < 18:
            steps = random.randint(200, 800)
        else:
            steps = random.randint(50, 200)

        if scenario == "bad_vitals":
            steps = max(0, steps - random.randint(50, 200))

        sleep_hours = 0.0
        if 22 <= hour_of_day or hour_of_day < 6:
            sleep_hours = _clamp(random.gauss(0.9, 0.1), 0.5, 1.0)
            if scenario == "bad_vitals":
                sleep_hours *= 0.7

        readings.append(
            VitalReading(
                timestamp=ts,
                resting_hr_bpm=round(hr, 1),
                hrv_sdnn_ms=round(hrv, 1),
                spo2_pct=round(spo2, 1),
                step_count=steps,
                sleep_hours=round(sleep_hours, 2),
            )
        )

    return readings


def generate_baseline_history(
    patient: PatientProfile,
    medication: MedicationProfile,
    end_time: datetime,
    days: int = 7,
) -> List[VitalReading]:
    """Generate `days` worth of normal (adherent) vital readings as initial history."""
    readings = []
    start = end_time - timedelta(days=days)
    current = start
    while current < end_time:
        step_readings = generate_vitals_for_step(
            patient=patient,
            medication=medication,
            start_time=current,
            consecutive_missed=0,
            scenario="dose_taken",
        )
        readings.extend(step_readings)
        current += timedelta(hours=SCENARIO_TIME_STEP_HOURS)
    return readings

from datetime import datetime, timedelta

import streamlit as st

from app.config import MEDICATIONS, SCENARIO_TIME_STEP_HOURS, MedicationProfile
from app.engine.adherence_model import predict_adherence
from app.engine.deterioration_model import detect_deterioration
from app.engine.intervention import determine_intervention
from app.generators.dispenser_generator import (
    generate_baseline_dispenser_history,
    generate_dispenser_event,
)
from app.generators.vitals_generator import (
    generate_baseline_history,
    generate_vitals_for_step,
)
from app.models.patient import PatientProfile


def initialize_state(patient: PatientProfile) -> None:
    medication = MEDICATIONS[patient.medication_key]
    now = datetime(2026, 3, 1, 8, 0, 0)

    vitals = generate_baseline_history(patient, medication, end_time=now, days=7)
    dispenser = generate_baseline_dispenser_history(medication, end_time=now, days=7)

    adherence = predict_adherence(dispenser, patient)
    deterioration_pred = detect_deterioration(vitals, patient, medication)
    prediction = determine_intervention(adherence, deterioration_pred, now.isoformat())

    st.session_state["selected_patient_id"] = patient.id
    st.session_state["current_time"] = now
    st.session_state["vitals_history"] = vitals
    st.session_state["dispenser_history"] = dispenser
    st.session_state["prediction_history"] = [prediction]
    st.session_state["consecutive_missed"] = 0
    st.session_state["event_log"] = [
        {
            "time": now.isoformat(),
            "event": "Simulation initialized with 7 days of baseline data",
            "intervention": prediction.intervention,
        }
    ]
    st.session_state["initialized"] = True


def advance_scenario(scenario: str, patient: PatientProfile) -> None:
    medication = MEDICATIONS[patient.medication_key]
    current_time: datetime = st.session_state["current_time"]
    new_time = current_time + timedelta(hours=SCENARIO_TIME_STEP_HOURS)

    dose_taken = scenario in ("dose_taken", "bad_vitals")

    if scenario == "dose_missed":
        st.session_state["consecutive_missed"] += 1
    elif scenario == "dose_taken":
        st.session_state["consecutive_missed"] = 0
    # bad_vitals: dose is taken, but vitals spike for external reasons

    event = generate_dispenser_event(current_time, medication, dose_taken)
    st.session_state["dispenser_history"].append(event)

    new_vitals = generate_vitals_for_step(
        patient=patient,
        medication=medication,
        start_time=current_time,
        consecutive_missed=st.session_state["consecutive_missed"],
        scenario=scenario,
    )
    st.session_state["vitals_history"].extend(new_vitals)

    adherence = predict_adherence(st.session_state["dispenser_history"], patient)
    deterioration_pred = detect_deterioration(
        st.session_state["vitals_history"], patient, medication
    )
    prediction = determine_intervention(
        adherence, deterioration_pred, new_time.isoformat()
    )
    st.session_state["prediction_history"].append(prediction)

    scenario_labels = {
        "dose_taken": "Patient took dose on time",
        "dose_missed": "Patient missed scheduled dose",
        "bad_vitals": "Dose taken but vitals deteriorating (external cause)",
    }
    st.session_state["event_log"].append(
        {
            "time": new_time.isoformat(),
            "event": scenario_labels.get(scenario, scenario),
            "risk": adherence.risk_level,
            "anomaly": deterioration_pred.anomaly_score,
            "intervention": prediction.intervention,
        }
    )

    st.session_state["current_time"] = new_time

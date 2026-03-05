from typing import List

import streamlit as st

from app.config import MEDICATIONS
from app.models.patient import PatientProfile


def render_sidebar(personas: List[PatientProfile]) -> PatientProfile:
    st.sidebar.title("Ami")
    st.sidebar.caption("AI Medication Adherence Monitor")
    st.sidebar.divider()

    names = [p.name for p in personas]
    selected_name = st.sidebar.selectbox("Select Patient", names)
    patient = next(p for p in personas if p.name == selected_name)
    medication = MEDICATIONS[patient.medication_key]

    st.sidebar.subheader("Patient Profile")
    st.sidebar.markdown(f"**Age**: {patient.age}")
    st.sidebar.markdown(f"**Comorbidities**: {', '.join(patient.comorbidities)}")
    st.sidebar.markdown(f"**Historical Adherence**: {patient.adherence_history_pct}%")
    st.sidebar.markdown(f"*{patient.persona_description}*")

    st.sidebar.divider()
    st.sidebar.subheader("Medication")
    st.sidebar.markdown(f"**{medication.name}** ({medication.drug_class})")
    st.sidebar.markdown(f"**Dosage**: {patient.dosage_mg} {medication.dose_unit}")
    freq_label = "Twice daily" if medication.frequency == "2x_daily" else "Once daily"
    st.sidebar.markdown(f"**Frequency**: {freq_label}")

    # Medication effect explanation
    effects = []
    if medication.hr_reduction_bpm > 0:
        effects.append(f"reduces resting HR by ~{medication.hr_reduction_bpm:.0f} bpm")
    if medication.hrv_increase_ms > 0:
        effects.append(f"increases HRV by ~{medication.hrv_increase_ms:.0f} ms")
    if medication.spo2_effect > 0:
        effects.append(f"improves SpO2 by ~{medication.spo2_effect:.1f}%")
    effect_str = ", ".join(effects) if effects else "minimal detectable wearable signal"
    st.sidebar.info(
        f"**Expected effect**: {medication.name} {effect_str}. "
        f"Missing doses reverses this within ~{medication.washout_days} days."
    )

    st.sidebar.markdown(
        f"**Signal Strength**: {medication.signal_strength}",
        help="How clearly this drug's effect shows on wearable sensors. Strong = easy to detect, Subtle = harder to distinguish from noise.",
    )

    st.sidebar.divider()
    st.sidebar.subheader("Personal Baselines")
    col1, col2, col3 = st.sidebar.columns(3)
    col1.metric("HR", f"{patient.baseline_hr} bpm")
    col2.metric("HRV", f"{patient.baseline_hrv} ms")
    col3.metric("SpO2", f"{patient.baseline_spo2}%")

    return patient

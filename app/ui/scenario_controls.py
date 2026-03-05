import streamlit as st

from app.config import MEDICATIONS
from app.models.patient import PatientProfile
from app.state import advance_scenario, initialize_state


def render_scenario_controls(patient: PatientProfile) -> None:
    medication = MEDICATIONS[patient.medication_key]

    st.caption("Each action advances the simulation by 8 hours (one dose window).")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("Simulate Dose Taken", use_container_width=True):
            advance_scenario("dose_taken", patient)
            st.rerun()
        st.caption("Patient takes medication on time. Vitals stay near baseline.")

    with col2:
        if st.button("Simulate Dose Missed", use_container_width=True):
            advance_scenario("dose_missed", patient)
            st.rerun()
        st.caption("Patient misses scheduled dose. Vitals begin drifting.")

    with col3:
        if st.button("Simulate Bad Vitals", use_container_width=True):
            advance_scenario("bad_vitals", patient)
            st.rerun()
        st.caption("Dose taken but vitals spike from external cause (stress, illness).")

    with col4:
        if st.button("Reset Simulation", use_container_width=True):
            initialize_state(patient)
            st.rerun()
        st.caption("Restart simulation with 7 days of baseline data.")

    missed = st.session_state.get("consecutive_missed", 0)
    current_time = st.session_state.get("current_time")

    info_col1, info_col2, info_col3 = st.columns(3)
    if current_time:
        info_col1.metric("Simulation Time", current_time.strftime("%b %d, %H:%M"))
    info_col2.metric("Consecutive Missed", missed)
    washout_doses = int(medication.washout_days * (2 if medication.frequency == "2x_daily" else 1))
    info_col3.metric(
        "Washout Progress",
        f"{min(missed, washout_doses)}/{washout_doses} doses",
        help=f"Drug effect fully wears off after ~{medication.washout_days} days ({washout_doses} doses).",
    )

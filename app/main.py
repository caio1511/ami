import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from app.generators.patient_generator import get_personas
from app.state import initialize_state
from app.ui.charts import render_vitals_charts
from app.ui.dispenser_timeline import render_dispenser_timeline
from app.ui.event_log import render_event_log
from app.ui.prediction_panel import render_prediction_panel
from app.ui.scenario_controls import render_scenario_controls
from app.ui.sidebar import render_sidebar


def main() -> None:
    st.set_page_config(
        page_title="Ami - Medication Adherence Monitor",
        layout="wide",
    )

    personas = get_personas()
    patient = render_sidebar(personas)

    needs_init = (
        not st.session_state.get("initialized")
        or st.session_state.get("selected_patient_id") != patient.id
    )
    if needs_init:
        initialize_state(patient)

    st.title("Ami -- AI Medication Adherence Monitor")
    st.markdown(
        "Simulates a multi-modal ML pipeline that fuses **IoT pill dispenser events** "
        "and **Apple Watch vital signs** to predict missed doses and detect health "
        "deterioration in seniors on antihypertensive therapy. "
        "See **Model Details** in the sidebar for the full architecture and decision logic."
    )

    with st.expander("How it works"):
        st.markdown(
            """
**Two AI models run on each time step:**

1. **Adherence Risk** -- Analyzes dispenser event patterns over the last 7 days
   to predict whether the patient is likely to miss their next dose.
   Outputs a risk level (low / medium / high) with confidence score.

2. **Health Deterioration** -- Compares current vital signs against the patient's
   personal baseline. When vitals drift in ways consistent with non-adherence
   (e.g., HR rising after missed beta-blocker doses), it flags an anomaly.

**Graduated intervention based on both models:**

| Adherence Risk | Vitals Normal | Vitals Warning | Vitals Critical |
|---|---|---|---|
| Low | No action | Reminder | Reminder |
| Medium | Reminder | Caregiver alert | Clinician flag |
| High | Caregiver alert | Clinician flag | Clinician flag |

**Try it:** Select a patient, then click "Simulate Dose Missed" 3-4 times to
watch vitals drift and the intervention escalate. Patients on beta-blockers
(Maria, Carlos) show the strongest signal.
"""
        )

    st.markdown("---")
    render_scenario_controls(patient)
    st.markdown("---")

    st.subheader("Vital Signs")
    render_vitals_charts(
        st.session_state["vitals_history"],
        patient,
        st.session_state["dispenser_history"],
    )

    st.subheader("Dispenser Events")
    render_dispenser_timeline(st.session_state["dispenser_history"])

    st.markdown("---")
    st.subheader("AI Prediction")
    if st.session_state.get("prediction_history"):
        render_prediction_panel(st.session_state["prediction_history"][-1], patient)

    st.markdown("---")
    st.subheader("Event History")
    render_event_log(st.session_state["event_log"])


if __name__ == "__main__":
    main()

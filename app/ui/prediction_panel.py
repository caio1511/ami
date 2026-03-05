import streamlit as st

from app.config import MEDICATIONS, MedicationProfile
from app.models.patient import PatientProfile
from app.models.prediction import CombinedPrediction

RISK_COLORS = {"low": "green", "medium": "orange", "high": "red"}
ALERT_COLORS = {"normal": "green", "watch": "blue", "warning": "orange", "critical": "red"}

INTERVENTION_STYLES = {
    "none": (
        "No Action Required",
        "border: 2px solid #4caf50; padding: 16px; border-radius: 8px; font-size: 1.1em;",
    ),
    "reminder": (
        "Send Reminder to Patient",
        "border: 2px solid #ff9800; padding: 16px; border-radius: 8px; font-size: 1.1em;",
    ),
    "caregiver_alert": (
        "Alert Caregiver",
        "border: 2px solid #f57c00; padding: 16px; border-radius: 8px; font-size: 1.1em; font-weight: bold;",
    ),
    "clinician_flag": (
        "Flag for Clinician Review",
        "border: 2px solid #d32f2f; padding: 16px; border-radius: 8px; font-size: 1.1em; font-weight: bold;",
    ),
}

INTERVENTION_ICONS = {
    "none": "&#9989;",
    "reminder": "&#128276;",
    "caregiver_alert": "&#9888;&#65039;",
    "clinician_flag": "&#128680;",
}


def render_prediction_panel(prediction: CombinedPrediction, patient: PatientProfile) -> None:
    adh = prediction.adherence
    det = prediction.deterioration
    medication = MEDICATIONS[patient.medication_key]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Adherence Risk** (predicts missed doses)")
        risk_color = RISK_COLORS.get(adh.risk_level, "gray")
        st.markdown(
            f"Risk: :{risk_color}[**{adh.risk_level.upper()}**] "
            f"(confidence: {adh.confidence:.0%})"
        )
        st.metric("Missed Doses (last 7 days)", adh.missed_doses_recent)
        st.progress(adh.regularity_score, text=f"Regularity: {adh.regularity_score:.0%}")
        st.caption(adh.reasoning)

        with st.expander("How adherence risk is calculated"):
            st.markdown(
                f"""
This model analyzes the **IoT dispenser event log** over the last 7 days:

- **Regularity score**: ratio of on-time doses to total scheduled doses
- **Missed dose count**: how many scheduled doses had no dispenser "opened" event
- **Historical adherence**: this patient's long-term adherence rate ({patient.adherence_history_pct}%) adjusts confidence

**Decision rules:**
- 0 missed + regularity > 90% = **LOW** risk
- 1-2 missed or regularity 60-90% = **MEDIUM** risk
- 3+ missed or regularity < 60% = **HIGH** risk

Confidence is boosted when the patient's historical pattern aligns with the current prediction.
"""
            )

    with col2:
        st.markdown("**Health Deterioration** (detects vital sign deviation)")
        alert_color = ALERT_COLORS.get(det.alert_level, "gray")
        st.markdown(
            f"Alert: :{alert_color}[**{det.alert_level.upper()}**] "
            f"(anomaly score: {det.anomaly_score:.3f})"
        )
        st.caption("Anomaly score: 0 = normal, 1 = severe deviation from baseline")
        dev_col1, dev_col2, dev_col3 = st.columns(3)
        dev_col1.metric(
            "HR",
            f"{det.hr_deviation_pct:+.1f}%",
            help=f"Baseline: {patient.baseline_hr} bpm",
        )
        dev_col2.metric(
            "HRV",
            f"{det.hrv_deviation_pct:+.1f}%",
            help=f"Baseline: {patient.baseline_hrv} ms",
        )
        dev_col3.metric(
            "SpO2",
            f"{det.spo2_deviation_pct:+.1f}%",
            help=f"Baseline: {patient.baseline_spo2}%",
        )
        st.caption(det.reasoning)

        with st.expander("How health deterioration is detected"):
            st.markdown(
                f"""
This model compares **Apple Watch vital signs** against this patient's personal baseline,
weighted by how strongly **{medication.name}** ({medication.drug_class}) affects each signal:

| Vital | Baseline | Drug Effect | Signal Strength |
|---|---|---|---|
| Heart Rate | {patient.baseline_hr} bpm | {medication.name} reduces HR by ~{medication.hr_reduction_bpm:.0f} bpm | {medication.signal_strength} |
| Heart Rate Variability | {patient.baseline_hrv} ms | {medication.name} increases HRV by ~{medication.hrv_increase_ms:.0f} ms | {medication.signal_strength} |
| Blood Oxygen | {patient.baseline_spo2}% | {medication.name} improves SpO2 by ~{medication.spo2_effect:.1f}% | {medication.signal_strength} |

**When the patient misses doses**, the drug effect wears off over ~{medication.washout_days} days.
For example, missed beta-blocker doses cause resting HR to rise back toward the unmedicated baseline.

**Anomaly score** = weighted combination of HR deviation (50%), HRV deviation (30%), SpO2 deviation (20%),
scaled by the drug's signal strength ({medication.signal_strength}).

**Alert levels**: < 0.2 = normal, 0.2-0.5 = watch, 0.5-0.75 = warning, > 0.75 = critical
"""
            )

    # Intervention banner
    st.markdown("")
    label, style = INTERVENTION_STYLES.get(
        prediction.intervention, ("Unknown", "padding: 16px;")
    )
    icon = INTERVENTION_ICONS.get(prediction.intervention, "")
    st.markdown(
        f'<div style="{style}">'
        f"{icon} <strong>Intervention: {label}</strong><br/>"
        f"{prediction.intervention_reason}</div>",
        unsafe_allow_html=True,
    )

    with st.expander("How the intervention is decided"):
        st.markdown(
            f"""
The system **cross-references both models** to determine the appropriate response.
The adherence risk level (from dispenser data) and the health alert level
(from vital signs) are combined using this escalation matrix:

| Adherence Risk | Vitals Normal/Watch | Vitals Warning | Vitals Critical |
|---|---|---|---|
| **Low** | No action | Reminder | Reminder |
| **Medium** | Reminder | Caregiver alert | Clinician flag |
| **High** | Caregiver alert | Clinician flag | Clinician flag |

**Current state**: Adherence risk = **{adh.risk_level}**, Health alert = **{det.alert_level}**
&rarr; Intervention = **{label}**

This graduated approach balances the cost of **alert fatigue** (too many false alarms)
against the risk of **missed deterioration** (not intervening when vitals are declining).
"""
        )

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st

from app.config import MEDICATIONS

st.set_page_config(
    page_title="Ami - Model Details",
    layout="wide",
)

st.title("Model Details")
st.markdown(
    "This page documents how Ami's AI pipeline works: the data sources, "
    "the two prediction models, and the intervention decision engine."
)

# ---------------------------------------------------------------------------
# Data Pipeline Overview
# ---------------------------------------------------------------------------
st.header("Data Pipeline Overview")

st.markdown(
    """
```
+------------------+     +-------------------+     +------------------+
|   Apple Watch    |     |   IoT Dispenser   |     |  Patient Profile |
|  (Vital Signs)   |     |  (Event Logs)     |     |  + Medication DB |
+--------+---------+     +---------+---------+     +--------+---------+
         |                         |                         |
         v                         v                         |
+------------------+     +-------------------+               |
|  Vital Sign      |     |  Dispenser Event  |               |
|  Aggregation     |     |  Analysis         |               |
|  (last 8 hours)  |     |  (last 7 days)    |               |
+--------+---------+     +---------+---------+               |
         |                         |                         |
         v                         v                         v
+------------------+     +-------------------+     +------------------+
|    MODEL B       |     |    MODEL A        |     | Medication       |
|  Health          |     |  Adherence Risk   |<----|  Cross-Reference |
|  Deterioration   |<----|  Prediction       |     | (signal weights, |
|  Detection       |     |                   |     |  drug effects)   |
+--------+---------+     +---------+---------+     +------------------+
         |                         |
         v                         v
     +---+-------------------------+---+
     |     INTERVENTION ENGINE         |
     |  Combines risk + alert level    |
     |  into graduated response        |
     +---+----------+----------+-------+
         |          |          |
         v          v          v
      No Action  Reminder  Caregiver    Clinician
                            Alert        Flag
```

**Data sources feed two independent models.** Model A analyzes behavioral patterns from the
IoT dispenser. Model B analyzes physiological signals from the Apple Watch. Both models are
cross-referenced with the patient's medication profile -- because different drugs produce
different detectable signals on consumer wearables. The Intervention Engine combines both
outputs to determine the appropriate response.
"""
)

# ---------------------------------------------------------------------------
# Data Class Diagram
# ---------------------------------------------------------------------------
st.header("Data Class Diagram")

st.markdown(
    "The diagram below shows every data entity in Ami's pipeline, its attributes, "
    "and how entities relate to one another -- from raw data sources through model "
    "outputs to the final intervention decision."
)

st.markdown(
    """
```mermaid
classDiagram
    direction LR

    class PatientProfile {
        id : str
        name : str
        age : int
        medication_key : str
        dosage_mg : float
        comorbidities : List~str~
        adherence_history_pct : float
        baseline_hr : float
        baseline_hrv : float
        baseline_spo2 : float
        persona_description : str
    }

    class MedicationProfile {
        name : str
        drug_class : str
        dose_range : Tuple~float, float~
        dose_unit : str
        frequency : str
        hr_reduction_bpm : float
        hrv_increase_ms : float
        spo2_effect : float
        onset_hours : float
        washout_days : float
        signal_strength : str
    }

    class VitalReading {
        timestamp : datetime
        resting_hr_bpm : float
        hrv_sdnn_ms : float
        spo2_pct : float
        step_count : int
        sleep_hours : float
    }

    class DispenserEvent {
        timestamp : datetime
        compartment_id : str
        status : str
        scheduled_time : datetime
    }

    class AdherencePrediction {
        risk_level : str
        confidence : float
        missed_doses_recent : int
        regularity_score : float
        reasoning : str
    }

    class DeteriorationDetection {
        anomaly_score : float
        alert_level : str
        hr_deviation_pct : float
        hrv_deviation_pct : float
        spo2_deviation_pct : float
        reasoning : str
    }

    class CombinedPrediction {
        intervention : str
        intervention_reason : str
        timestamp : str
    }

    PatientProfile --> MedicationProfile : medication_key
    PatientProfile "1" --> "*" VitalReading : Apple Watch stream
    PatientProfile "1" --> "*" DispenserEvent : IoT dispenser log
    DispenserEvent "*" --> "1" AdherencePrediction : Model A input
    VitalReading "*" --> "1" DeteriorationDetection : Model B input
    MedicationProfile --> DeteriorationDetection : signal weights
    MedicationProfile --> AdherencePrediction : drug frequency
    CombinedPrediction --> AdherencePrediction : adherence
    CombinedPrediction --> DeteriorationDetection : deterioration
```

**Reading the diagram**:
- **Left side** -- raw data sources: `PatientProfile` links to a `MedicationProfile`
  (via `medication_key`) and produces streams of `VitalReading` (Apple Watch)
  and `DispenserEvent` (IoT dispenser) records.
- **Center** -- model outputs: Model A consumes dispenser events to produce an
  `AdherencePrediction`; Model B consumes vital readings to produce a
  `DeteriorationDetection`. Both models use the patient's `MedicationProfile`
  to calibrate their thresholds and signal weights.
- **Right side** -- `CombinedPrediction` aggregates both model outputs and
  determines the intervention level (none / reminder / caregiver alert /
  clinician flag).
"""
)

# ---------------------------------------------------------------------------
# Model A -- Adherence Risk Prediction
# ---------------------------------------------------------------------------
st.header("Model A -- Adherence Risk Prediction")

st.subheader("Purpose")
st.markdown(
    "Predicts whether the patient is at risk of missing their next dose, "
    "**before** it happens. This enables proactive intervention rather than "
    "reactive alerts after a dose is already missed."
)

st.subheader("Data Source")
st.markdown(
    """
**IoT pill dispenser event logs** (e.g., spencer smart dispenser):
- Each scheduled dose generates either an "opened" event (dose taken) or a "missed" event
- Events include timestamp, compartment ID (morning/evening), and status
- The model analyzes the **last 7 days** of events
"""
)

st.subheader("Input Features")
st.markdown(
    """
| Feature | Description | How it's computed |
|---|---|---|
| **Missed dose count** | Number of doses not taken in the last 7 days | Count of "missed" events |
| **Regularity score** | Ratio of on-time doses to total scheduled | `opened_count / total_scheduled` (0.0 to 1.0) |
| **Historical adherence** | Patient's long-term adherence percentage | From patient profile (e.g., 95% for consistently adherent) |
"""
)

st.subheader("Decision Rules")
st.markdown(
    """
| Condition | Risk Level | Base Confidence |
|---|---|---|
| 0 missed doses AND regularity > 90% | **LOW** | 90% |
| 1-2 missed doses OR regularity 60-90% | **MEDIUM** | 72% |
| 3+ missed doses OR regularity < 60% | **HIGH** | 82% |

**Confidence adjustment**: When the patient's historical adherence pattern aligns with the
current prediction, confidence is boosted by 5 percentage points (capped at 98%).
For example, a "low risk" prediction for a patient with 95% historical adherence gets a
confidence boost, because the historical data supports the prediction.
"""
)

st.subheader("Processing Flow")
st.markdown(
    """
```
Dispenser Event Log (7 days)
        |
        v
+-------------------+
| Feature Extraction |
| - Count missed     |
| - Calc regularity  |
| - Load history %   |
+-------------------+
        |
        v
+-------------------+
| Rule Engine        |
| - Apply thresholds |
| - Adjust confidence|
+-------------------+
        |
        v
  Risk Level (low/medium/high)
  + Confidence (0-98%)
  + Reasoning text
```
"""
)

st.info(
    "**PoC note**: In a production system, this would be an XGBoost/LightGBM classifier "
    "trained on real dispenser data with additional features like time-of-day, day-of-week, "
    "and patient behavioral cluster. The rule-based mock here demonstrates the same input/output "
    "contract the real model would follow."
)

# ---------------------------------------------------------------------------
# Model B -- Health Deterioration Detection
# ---------------------------------------------------------------------------
st.header("Model B -- Health Deterioration Detection")

st.subheader("Purpose")
st.markdown(
    "Detects when a patient's vital signs are deviating from their **personal baseline** "
    "in ways that may be consistent with non-adherence or other health concerns. "
    "This closes the feedback loop: instead of just knowing a dose was missed, "
    "the system detects the **physiological consequence**."
)

st.subheader("Data Source")
st.markdown(
    """
**Apple Watch vital signs** (continuous monitoring):
- Resting Heart Rate (HR) in bpm
- Heart Rate Variability (HRV, SDNN) in ms
- Blood Oxygen Saturation (SpO2) in %

The model analyzes the **last 8 readings** (approximately 8 hours of data).
"""
)

st.subheader("How It Works")
st.markdown(
    """
1. **Compute recent averages**: Mean HR, HRV, and SpO2 over the last 8 readings
2. **Calculate deviation from personal baseline**: Each patient has their own
   baseline values (measured during stable, adherent periods)
   - HR deviation: `(recent_HR - baseline_HR) / baseline_HR * 100`
   - HRV deviation: `(baseline_HRV - recent_HRV) / baseline_HRV * 100`
   - SpO2 deviation: `(baseline_SpO2 - recent_SpO2) / baseline_SpO2 * 100`
3. **Apply medication signal weight**: Different drugs have different detectability
   on wearable sensors
4. **Compute anomaly score**: Weighted combination of normalized deviations
"""
)

st.subheader("Medication Cross-Reference")
st.markdown(
    "Each antihypertensive produces different physiological effects when taken regularly. "
    "When doses are missed, these effects wear off over the washout period, "
    "creating detectable signal changes on the Apple Watch."
)

med_rows = []
for key, med in MEDICATIONS.items():
    med_rows.append(
        {
            "Medication": med.name,
            "Drug Class": med.drug_class,
            "HR Reduction": f"{med.hr_reduction_bpm:.0f} bpm",
            "HRV Increase": f"{med.hrv_increase_ms:.0f} ms",
            "SpO2 Effect": f"{med.spo2_effect:.1f}%",
            "Washout": f"{med.washout_days} days",
            "Signal": med.signal_strength,
            "Weight": {"strong": "1.0", "moderate": "0.7", "subtle": "0.4"}[
                med.signal_strength
            ],
        }
    )
st.table(med_rows)

st.markdown(
    """
**Example**: A patient on **Metoprolol** (beta-blocker) who misses doses for 2-3 days
will see their resting HR rise by up to ~12 bpm as the drug effect wears off.
This creates a strong, detectable signal (weight = 1.0) on the Apple Watch.

In contrast, **Amlodipine** (calcium channel blocker) produces only a mild HR increase
of ~2 bpm -- a subtle signal (weight = 0.4) that is harder to distinguish from
normal physiological noise.
"""
)

st.subheader("Anomaly Score Formula")
st.markdown(
    """
```
HR_score  = min(1.0, |HR_deviation_%|  / 15.0) * signal_weight
HRV_score = min(1.0, |HRV_deviation_%| / 30.0) * signal_weight
SpO2_score= min(1.0, |SpO2_deviation_%|/ 3.0)  * signal_weight

anomaly_score = HR_score * 0.5 + HRV_score * 0.3 + SpO2_score * 0.2
```

Heart rate gets the highest weight (50%) because it is the most reliably measured
vital sign on consumer wearables and shows the clearest response to
antihypertensive medication changes.
"""
)

st.subheader("Alert Level Thresholds")

st.markdown(
    """
| Anomaly Score | Alert Level | Meaning |
|---|---|---|
| < 0.20 | **NORMAL** | Vitals within expected range |
| 0.20 - 0.50 | **WATCH** | Minor deviation; could be normal variation |
| 0.50 - 0.75 | **WARNING** | Notable deviation; consistent with non-adherence effects |
| > 0.75 | **CRITICAL** | Severe deviation; urgent clinical attention may be needed |
"""
)

st.info(
    "**PoC note**: In production, this would be an LSTM Autoencoder trained on vital sign "
    "windows during confirmed adherence periods. The reconstruction error would serve as "
    "the anomaly score -- rising when vitals diverge from learned 'healthy adherence' patterns. "
    "A simpler alternative uses anomaly detection on ARIMA residuals."
)

# ---------------------------------------------------------------------------
# Intervention Engine
# ---------------------------------------------------------------------------
st.header("Intervention Engine -- Graduated Response")

st.subheader("Purpose")
st.markdown(
    "Combines the outputs of both models to determine the appropriate intervention. "
    "The key principle: **the system should not just report 'you missed a dose' -- "
    "it should report 'you missed doses and your vitals are showing the effect.'** "
    "This provides clinical evidence, not just behavioral nudges."
)

st.subheader("Escalation Matrix")
st.markdown(
    "The intervention is determined by crossing the adherence risk level (from Model A) "
    "with the health alert level (from Model B):"
)

st.markdown(
    """
| | Vitals: Normal | Vitals: Watch | Vitals: Warning | Vitals: Critical |
|---|---|---|---|---|
| **Risk: Low** | No action | No action | Reminder | Reminder |
| **Risk: Medium** | Reminder | Reminder | Caregiver Alert | Clinician Flag |
| **Risk: High** | Caregiver Alert | Caregiver Alert | Clinician Flag | Clinician Flag |
"""
)

st.subheader("Intervention Types")
st.markdown(
    """
| Intervention | Target | Action |
|---|---|---|
| **No Action** | -- | Patient is adherent and vitals are normal. No intervention needed. |
| **Reminder** | Patient | Personalized reminder sent to the patient's device, timed for when they are most responsive. |
| **Caregiver Alert** | Caregiver | Notification sent to the designated caregiver that the patient may need assistance with medication. |
| **Clinician Flag** | Clinician | Alert on the clinician dashboard indicating vitals and adherence warrant professional review. |
"""
)

st.subheader("Design Rationale")
st.markdown(
    """
The matrix is deliberately **asymmetric toward sensitivity** (catching real problems)
over specificity (avoiding false alarms). This reflects the clinical reality that:

- **Missing real deterioration** has a very high cost (stroke, hospitalization, death)
- **Alert fatigue** has a moderate cost (patient/caregiver ignoring alerts over time)

For this reason, the system escalates aggressively when both models agree there is a
problem (high risk + critical vitals = clinician flag), but allows some tolerance
when only one model flags an issue (high risk + normal vitals = caregiver alert,
not clinician flag -- because the patient may simply be forgetful without
health consequences yet).

**Sequential escalation**: In a production deployment, the system would follow a
time-based escalation policy -- gentle nudge first, escalating on non-response,
each step informed by model confidence and patient response history. Timing optimization
(when is the patient most responsive?) can be framed as a reinforcement learning problem.
"""
)

st.info(
    "**PoC note**: The current implementation uses a static lookup matrix. A production "
    "system would incorporate patient response history, time-of-day optimization, "
    "and potentially a reinforcement learning agent to balance exploration "
    "(trying new intervention timings) with exploitation (using known effective timings)."
)

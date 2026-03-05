# Ami -- AI/ML for Medication Adherence Monitoring in Seniors

**MIT AI & ML Project | Group 1 | 2026**
Ana Rodarte, Caio Pereira, Daniel Chester, Marcio Moraes

---

## 1. Problem Statement

Medication non-adherence among seniors on antihypertensive therapy is a silent public health crisis. The consequences include uncontrolled blood pressure, elevated stroke and heart attack risk, preventable hospitalizations, and an estimated cost of hundreds of billions of dollars annually worldwide.

Current solutions address fragments of this problem but none close the full loop:

| Solution Category | What It Does | What It Misses |
|---|---|---|
| **Reminder systems** | Personalized alerts via voice, text, or calls; adherence improvements up to 72% in mild dementia cases [^3] | No verification of intake; no link to health outcomes |
| **Smart dispensers** (e.g., spencer) | Confirm compartment was opened; integrate with EHRs; real-time alerts [^4] | Confirm pill *removal*, not consumption or sustained adherence |
| **Computer vision** (e.g., PillVision) | Pill identity verification via smartphone camera; 90%+ accuracy [^7][^8] | No tracking of downstream health impact |
| **Predictive analytics** | Forecast non-adherence risk from patient data; flag adverse drug events [^5][^6] | Typically isolated models, not integrated with real-time physiological feedback |
| **Virtual assistants / GenAI** | Conversational reminders; polypharmacy support via LLMs [^12][^13] | Rely on pre-trained models; thin ML component |

**The gap**: No existing system connects behavioral adherence patterns with physiological signals to intervene *before* health deteriorates.

---

## 2. Ami: The Proposed Solution

Ami is a digital health system -- named to evoke the idea of a caring friend -- that fuses IoT dispenser events, wearable vital signs, and patient history into a multi-modal ML pipeline. It does three things:

1. **Predicts** which patients risk missing their next dose, *before* it happens.
2. **Detects** early health deterioration from sustained non-adherence by monitoring physiological signals.
3. **Triggers graduated interventions** -- from gentle reminders to caregiver and clinician alerts -- calibrated by AI to each patient's profile.

The key differentiator: Ami does not just report "you missed a dose." It reports "you missed doses *and your vitals are showing the effect*." This closes the clinical feedback loop in a way no existing system does.

---

## 3. Why Antihypertensives

Antihypertensive medications produce physiological effects that are measurable by consumer wearables like the Apple Watch. This makes them uniquely suited for building a closed feedback loop between adherence behavior and health outcomes.

**Example**: A patient on beta-blockers who misses doses for 3+ days should show an upward resting heart rate trend -- a clean, detectable signal.

### Target Medications for Model Validation

Priority medications were selected based on how clearly their effects show up on consumer wearable sensors:

| Medication | Drug Class | Detectable Signal (Wearable) | Rationale |
|---|---|---|---|
| **Metoprolol / Atenolol** | Beta-blocker | Increased resting HR, decreased HRV (SDNN/RMSSD) | Clearest cardiac signal; resting HR rises within 2-3 days of missed doses. **Initial model priority.** |
| **Carvedilol** | Non-selective beta-blocker | Increased resting HR, decreased HRV | Dual alpha+beta action; robust wearable signal, widely prescribed. **Initial model priority.** |
| **Enalapril / Lisinopril** | ACE Inhibitor | HRV variation, SpO2 pattern | Affects heart rate variability; monitorable with Apple Watch sensors |
| **Losartan / Valsartan** | Angiotensin Receptor Blocker (ARB) | HRV pattern, nocturnal HR | Widely prescribed; documented HRV effect on non-adherence |
| **Amlodipine** | Calcium Channel Blocker | Mild increased resting HR, SpO2 | Subtler signal -- valuable for testing model robustness |
| **Hydrochlorothiazide** | Thiazide Diuretic | SpO2 pattern, activity level | Frequently combined with other antihypertensives; important for combination therapy cases |

### Clinical Context (Brazilian Market)

Systemic arterial hypertension is one of the most common chronic conditions worldwide and a leading risk factor for cardiovascular disease, stroke, kidney failure, and early mortality. In Brazilian clinical practice, the five most prescribed antihypertensives are:

| # | Medication | Class | Usual Dose | Frequency |
|---|---|---|---|---|
| 1 | Losartan | ARB | 50-100 mg | Once daily |
| 2 | Hydrochlorothiazide | Thiazide Diuretic | 12.5-25 mg | Once daily (morning) |
| 3 | Amlodipine | Calcium Channel Blocker | 5-10 mg | Once daily |
| 4 | Enalapril | ACE Inhibitor | 10-40 mg | 1-2x daily |
| 5 | Metoprolol | Beta-blocker | 50-200 mg | 1-2x daily |

Fixed-dose combination tablets (e.g., losartan + hydrochlorothiazide, valsartan + amlodipine) are common in Brazil and improve both blood pressure control and treatment adherence. Drug selection depends on age, diabetes status, kidney function, cardiovascular history, individual tolerability, and potential drug interactions.

**Key drug classes and their roles**:

- **ARBs (Losartan, Valsartan)**: Block angiotensin II effects, relaxing blood vessels. Good tolerability; most prescribed class in Brazil.
- **Thiazide Diuretics (Hydrochlorothiazide, Chlorthalidone)**: Reduce circulating fluid volume. Low cost, proven efficacy; often used as initial therapy or in combination.
- **Calcium Channel Blockers (Amlodipine)**: Relax vascular smooth muscle by blocking calcium entry. Particularly indicated for elderly patients.
- **ACE Inhibitors (Enalapril, Captopril)**: Reduce angiotensin II formation, promoting vasodilation and renal protection. Especially useful for patients with diabetes or chronic kidney disease. May cause dry cough, often leading to substitution with an ARB.
- **Beta-blockers (Metoprolol, Atenolol, Carvedilol)**: Primarily used when comorbidities are present (heart failure, arrhythmias, post-myocardial infarction). No longer first-line for uncomplicated hypertension alone, but remain essential in specific clinical contexts.

---

## 4. Competitive Advantage

Ami differentiates on four pillars:

| Differentiator | Description |
|---|---|
| **Multimodal Pipeline** | Fuses IoT dispenser event data, wearable vital signs (Apple Watch), and patient history into a single predictive model -- no competitor offers this in an integrated way |
| **Closing the Loop** | Connects adherence behavior with real physiological impact; detects the medication's effect on the body and alerts when that effect begins to fade |
| **AI-Graduated Intervention** | Risk model triggers progressive actions: gentle reminder, then caregiver notification, then clinical alert -- each calibrated by AI to the individual patient's profile and history |
| **Behavioral Cluster Personalization** | Patients are segmented into behavioral profiles (consistently adherent, time-variable, periodically non-adherent, chronically non-adherent) to calibrate models and intervention strategies per group |

---

## 5. Data Sources and Feature Engineering

| Source | Type | Key Features |
|---|---|---|
| IoT pill dispenser (e.g., spencer) | Event logs | Timestamp, compartment ID, opened/closed events |
| Apple Watch | Time series | Resting HR, HRV (SDNN/RMSSD), SpO2, step count, sleep duration |
| Patient profile | Structured | Age, prescribed medication, dosage, comorbidities, adherence history |
| Drug reference | Static | Expected HR/HRV effect magnitude, onset time, half-life |

### Data Conditioning

- **Alignment**: Continuous vitals and sparse dispenser events are resampled into common time windows (hourly or daily).
- **Missing data**: Short wearable gaps (under 1 hour) are forward-filled; longer gaps are flagged rather than imputed, since prolonged non-wear is itself a behavioral signal.
- **Feature engineering**: Rolling averages (7-day resting HR), time-since-last-dose, dose regularity score, deviation from personal vital sign baseline, adherence streak counters.
- **Dimensionality reduction**: PCA or tree-based feature importance rankings discard noise from raw sensor dimensions.

### Patient Segmentation

Unsupervised clustering (k-means or DBSCAN) on behavioral features identifies patient archetypes, each receiving tailored intervention strategies and model calibration:
- Consistently adherent
- Time-variable
- Periodically non-adherent
- Chronically non-adherent

---

## 6. ML Architecture

### Model A -- Adherence Prediction (Classification)

Predicts *before* a miss happens whether a patient will take their next dose (binary) or their risk level (low/medium/high).

- **Input features**: Dispenser patterns over 7-14 days, time-of-day, day-of-week, regularity score, recent miss count, patient cluster label
- **Primary model**: XGBoost / LightGBM (strong on tabular data, interpretable via feature importance)
- **Baseline**: Logistic Regression
- **Class imbalance handling**: SMOTE oversampling, class weighting, or threshold adjustment -- optimizing for recall on the non-adherent class

### Model B -- Health Deterioration Detection (Time Series Anomaly Detection)

Detects *consequences* of sustained non-adherence by flagging when vitals trend away from the patient's personal baseline.

- **Primary model**: LSTM Autoencoder trained on vital sign windows during confirmed adherence periods; reconstruction error rises when vitals deviate from learned patterns
- **Statistical alternative**: Anomaly detection on ARIMA residuals for interpretability
- **Trigger condition**: Vitals diverging in ways consistent with non-adherence (e.g., rising resting HR after 3+ missed days on beta-blockers)

### Model Integration

The system cross-references both models: dispenser-gap data from Model A and vital-sign anomalies from Model B are combined to produce evidence-backed alerts rather than behavioral nudges alone.

---

## 7. Evaluation Strategy

- **Classification metrics**: Precision, Recall, F1-score, AUC-ROC, AUC-PR -- optimizing for high recall on the non-adherent class (accuracy is misleading under class imbalance)
- **Anomaly detection metrics**: Time-to-detection after non-adherence onset; false positive rate (alert fatigue is a real clinical concern)
- **Validation strategy**: Temporal train/test split (no future data leakage) with patient-level cross-validation (no patient appears in both train and test sets)
- **Baseline comparison**: ML models vs. naive rules ("alert if dose is 2+ hours late" / "alert if HR exceeds a fixed threshold") -- the ML approach should outperform by adapting to individual baselines rather than population-level thresholds
- **Real-world validation**: A/B testing framework comparing AI adaptive reminders vs. fixed-schedule reminders
- **Generalization**: Models trained on one cohort may not transfer across different antihypertensives, age ranges, or comorbidities -- per-patient fine-tuning vs. population-level models must be evaluated

---

## 8. Deployment Architecture

```
[Apple Watch]          [IoT Dispenser]        [Patient Profile DB]
     |                       |                        |
     v                       v                        v
 +-----------+    +------------------+    +-------------------+
 | Edge Layer|    | Event Ingestion  |    | Structured Data   |
 | (Vitals   |    | (Dispenser Logs) |    | (History, Meds)   |
 | Aggregation)   +------------------+    +-------------------+
 +-----------+           |                        |
       |                 v                        v
       +---------> [Cloud ML Pipeline] <----------+
                   | Model A: Adherence Prediction    |
                   | Model B: Health Deterioration    |
                   | Model Drift Detection            |
                   +----------------------------------+
                              |
                              v
                   +---------------------+
                   | Intervention Engine  |
                   | (Graduated Policy)   |
                   +---------------------+
                              |
              +---------------+---------------+
              |               |               |
              v               v               v
        [Patient:       [Caregiver:     [Clinician:
         Gentle          Alert           Dashboard
         Reminder]       Notification]   Flag]
```

### Intervention Escalation Policy

Sequential escalation informed by model confidence and patient response history:

1. **Low risk** (adherent, vitals normal): No action
2. **Medium risk** (miss likely, vitals normal): Personalized reminder, timing optimized for when the patient is most responsive
3. **High risk** (2+ missed doses, vitals trending abnormal): Caregiver notification and clinician alert

The cost asymmetry between alert fatigue and missed deterioration justifies tuning toward higher sensitivity. Timing optimization (when is the patient most responsive?) can be framed as a reinforcement learning problem.

### Compliance Requirements

IRB approval, HIPAA compliance, and informed consent are recognized as mandatory for real-world deployment.

---

## References

[^3]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10697399/
[^4]: https://spencerhealthsolutions.com/blog/smart-medication-dispensing-in-nursing-homes-revolutionizing-elder-care/
[^5]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9714465/
[^6]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6097964/
[^7]: https://pillvision.com
[^8]: https://thesai.org/Downloads/Volume15No7/Paper_68-A_Computer_Vision_Based_Pill_Recognition_Application.pdf
[^12]: https://www.massgeneralbrigham.org/en/about/newsroom/articles/study-finds-chatgpt-shows-promise-as-medication-management-tool-could-help-improve-geriatric-health-care
[^13]: https://www.sciencedirect.com/science/article/pii/S277250142500003X

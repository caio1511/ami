# AI/ML for Medication Adherence Monitoring in Seniors on Antihypertensive Therapy

Group 1: Ana Rodarte, Caio Pereira, Daniel Chester, Marcio Moraes

## 0. Disclaimer

Our original project idea was broader in scope: a general-purpose AI assistant for seniors that would use voice activation and natural language interaction to support daily living, including medication management, appointment scheduling, and health monitoring. While compelling as a product vision, that direction leaned heavily on NLP/speech interfaces and software integration work, with the core ML component being relatively thin — essentially a wrapper around existing large language models.

We pivoted to the current proposal because it maps far more directly to the concepts covered in this course. Medication adherence monitoring on antihypertensive therapy gives us a well-scoped problem where we can exercise **supervised classification** (predicting missed doses), **anomaly detection on time series** (flagging vital sign deviations via LSTM autoencoders), **feature engineering** from heterogeneous data sources (tabular patient profiles, sparse IoT events, continuous wearable signals), **rigorous evaluation** under class imbalance (precision-recall trade-offs, temporal validation), and **decision-making under uncertainty** (graduated intervention policies, cost-asymmetric alert thresholds). In short, the current solution is narrower but far richer as a vehicle for applying the ML pipeline end-to-end — from data conditioning through deployment — rather than relying on pre-trained models for its intelligence.

## 1. Problem Description

Medication non-adherence in seniors on antihypertensive therapy leads to uncontrolled blood pressure, increased stroke and heart attack risk, and preventable hospitalizations. AI-powered reminder systems have shown adherence improvements up to 72% in mild dementia cases[^3], but most stop at reminders without closing the feedback loop between behavior and health outcomes. Smart dispensers like spencer[^4] confirm a pill was _removed_, not that it was taken or that adherence is sustained. Computer vision approaches like PillVision[^7] verify pill identity at intake but do not track downstream health impact. No existing system connects behavioral adherence patterns with physiological signals to intervene before health deteriorates.

**Proposed system**: A multi-modal ML pipeline fusing IoT dispenser events, wearable vital signs, and patient history to (1) predict which patients risk missing their next dose, (2) detect early health deterioration from sustained non-adherence, and (3) trigger graduated interventions, from reminders to caregiver and clinician alerts[^1].

**Why antihypertensives**: Their physiological effects are measurable by consumer wearables. Beta-blockers lower resting heart rate; ACE inhibitors affect HRV patterns. A patient on beta-blockers who misses doses for 3+ days should show an upward HR trend capturable by an Apple Watch.

## 2. Data

| Source                                 | Type        | Key Features                                                         |
| -------------------------------------- | ----------- | -------------------------------------------------------------------- |
| IoT pill dispenser (e.g., spencer[^4]) | Event logs  | Timestamp, compartment ID, opened/closed events                      |
| Apple Watch                            | Time series | Resting HR, HRV (SDNN/RMSSD), SpO2, step count, sleep duration       |
| Patient profile                        | Structured  | Age, prescribed medication, dosage, comorbidities, adherence history |
| Drug reference                         | Static      | Expected HR/HRV effect magnitude, onset time, half-life              |

**Data conditioning**:

- **Alignment and missing data**: Continuous vitals and sparse dispenser events are resampled into common time windows (hourly or daily). Short wearable gaps (under 1 hour) are forward-filled; longer gaps are flagged rather than imputed, since prolonged non-wear is itself a behavioral signal.
- **Feature engineering**: Rolling averages (7-day resting HR), time-since-last-dose, dose regularity score, deviation from personal vital sign baseline, and adherence streak counters. PCA or tree-based feature importance rankings discard noise from raw sensor dimensions.

**Patient segmentation**: Unsupervised clustering (k-means or DBSCAN) on behavioral features identifies archetypes (consistently adherent, time-variable, periodically non-adherent, chronically non-adherent), each receiving tailored intervention strategies and model calibration.

## 3. ML Modeling

**A. Adherence Prediction (Classification)**: predicts _before_ a miss happens.

- **Task**: Predict whether a patient will take their next dose (binary) or their risk level (low/medium/high), given recent history.
- **Input features**: Dispenser patterns over 7-14 days, time-of-day, day-of-week, regularity score, recent miss count, and patient cluster label.
- **Models**: XGBoost/LightGBM as primary (strong on tabular data, interpretable via feature importance). Logistic Regression as baseline. Ensemble approaches have shown effectiveness in comparable contexts[^5]. Class imbalance addressed via SMOTE, class weighting, or threshold adjustment, optimizing for recall.

**B. Health Deterioration Detection (Anomaly Detection)**: detects _consequences_ of sustained non-adherence.

- **Task**: Flag when vitals trend away from personal baseline in ways consistent with non-adherence (e.g., rising resting HR after 3+ missed days on beta-blockers).
- **Models**: LSTM autoencoder trained on "healthy adherence" windows. Reconstruction error rises when vitals deviate from learned patterns. A simpler alternative uses anomaly detection on ARIMA residuals.
- **Key linkage**: The system cross-references vital anomalies with dispenser gaps, reporting not just "you missed a dose" but "your vitals are showing the effect"[^6].

## 4. Evaluation

- **Classification metrics**: Precision, Recall, F1-score, AUC-ROC, and AUC-PR, optimizing for high recall on the non-adherent class (accuracy is misleading under class imbalance).
- **Anomaly detection metrics**: Time-to-detection after non-adherence begins and false positive rate (alert fatigue is a real clinical concern).
- **Validation strategy**: Temporal train/test split (no future leakage) with patient-level cross-validation ensuring no patient appears in both sets.
- **Baseline comparison**: ML models vs. naive rules ("alert if dose is 2+ hours late" / "alert if HR exceeds a fixed threshold"). The ML approach should outperform by adapting to individual baselines rather than population-level thresholds.
- **Generalization concerns**: Models trained on one cohort may not transfer across different antihypertensives, age ranges, or comorbidities. Per-patient fine-tuning vs. population-level models must be evaluated.

## 5. Decisions and Deployment

**Scenario analysis**: Risk scores trigger graduated interventions: low risk (adherent, vitals normal), no action; medium risk (miss likely, vitals normal), personalized reminder; high risk (2+ missed doses, vitals trending abnormal), caregiver and clinician alert[^1]. The cost asymmetry between alert fatigue and missed deterioration justifies tuning toward higher sensitivity.

**Sequential decision-making**: Escalation follows a sequential policy -- gentle nudge first, escalating on non-response, each step informed by model confidence and patient history[^2]. Timing optimization (when is the patient most responsive?) can be framed as a reinforcement learning problem balancing exploration with exploitation.

**Deployment**: Edge processing on the wearable (vital aggregation), cloud ML pipeline (inference), and clinician/caregiver dashboard. Model drift detection monitors changing patient conditions. A/B testing of adaptive vs. fixed-schedule reminders provides the real-world validation structure.

---

[^1]: https://www.seniorlivingu.com/blog/ai-in-senior-living-medication-management/

[^2]: https://caretec.ai/improving-medication-adherence-in-the-elderly-the-role-of-ai-in-medication-management

[^3]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10697399/

[^4]: https://spencerhealthsolutions.com/blog/smart-medication-dispensing-in-nursing-homes-revolutionizing-elder-care/

[^5]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9714465/

[^6]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6097964/

[^7]: https://pillvision.com

## Glossary

| Abbreviation | Full Term |
| ------------ | --------- |
| ACE | Angiotensin-Converting Enzyme |
| AI | Artificial Intelligence |
| ARIMA | Autoregressive Integrated Moving Average |
| AUC-PR | Area Under the Precision-Recall Curve |
| AUC-ROC | Area Under the Receiver Operating Characteristic Curve |
| DBSCAN | Density-Based Spatial Clustering of Applications with Noise |
| HR | Heart Rate |
| HRV | Heart Rate Variability |
| IoT | Internet of Things |
| LightGBM | Light Gradient Boosting Machine |
| LSTM | Long Short-Term Memory |
| ML | Machine Learning |
| NLP | Natural Language Processing |
| PCA | Principal Component Analysis |
| RMSSD | Root Mean Square of Successive Differences (between heartbeats) |
| SDNN | Standard Deviation of Normal-to-Normal intervals (between heartbeats) |
| SMOTE | Synthetic Minority Over-sampling Technique |
| SpO2 | Peripheral Blood Oxygen Saturation |
| XGBoost | Extreme Gradient Boosting |

AI/ML for Medication Adherence Monitoring in Seniors
Business Plan | MIT AI & ML Project | Group 1 | 2026

1. Company Overview
   Ami is a digital health startup dedicated to solving one of modern medicine's greatest
   challenges: medication non-adherence among seniors on antihypertensive therapy. Our
   name, Ami, evokes the idea of a caring friend — present, attentive, and reliable.
   We combine artificial intelligence, machine learning, and wearable technology to create
   the first system that not only reminds patients to take their medication, but also detects
   in real time the physiological effects of non-adherence — and intervenes proactively
   before health deteriorates.
2. The Problem
   Medication non-adherence among seniors on antihypertensive therapy is a silent public
   health crisis. The consequences are severe:
   • Uncontrolled blood pressure with elevated risk of stroke and heart attack
   • Preventable hospitalizations that strain healthcare systems
   • Estimated cost of hundreds of billions of dollars annually worldwide
   Current solutions are incomplete. Smart pill dispensers confirm that a compartment was
   opened, but not that the medication was actually taken. Reminder systems improve adherence
   but do not close the feedback loop between behavior and health outcomes. No existing system
   connects adherence patterns with physiological signals to intervene proactively.
3. Our Competitive Advantage
   Ami differentiates itself in the market through four unique pillars:
4. Medications for AI Model Testing
   To validate our ML pipeline, we selected antihypertensive medications with physiological
   effects measurable by consumer wearables (e.g., Apple Watch). The core criterion: the
   medication's effect must produce a detectable biometric signal when adherence is
   interrupted.
   The table below lists the priority medications for model testing and validation:
   Differentiator Description
   Multimodal Pipeline Fusion of IoT dispenser event data, wearable vital signs (Apple Watch), and
   patient history into a single predictive model — something no competitor
   offers in an integrated way.
   Closing the Loop While other systems stop at the reminder, Ami connects adherence
   behavior with real physiological impact. We detect the medication's effect
   on the body — and alert when that effect begins to fade.
   AI-Graduated Intervention A risk model that triggers progressive interventions: gentle reminder →
   caregiver notification → clinical alert. Each step is calibrated by AI based on
   the individual patient's profile and history.
   Behavioral Cluster
   Personalization
   We segment patients into behavioral profiles (consistently adherent, time-
   variable, periodically non-adherent, chronically non-adherent) to calibrate
   models and intervention strategies per group.
   Medication Drug Class Detectable Signal
   (Wearable)
   Why Test It?
   Metoprolol / Atenolol Beta-blocker ↑ Resting HR, ↓ HRV
   (SDNN/RMSSD)
   Clear cardiac effect; resting
   HR rises within 2-3 days of
   missed doses — strong,
   clean signal for training
   Carvedilol Non-selective beta-
   blocker
   ↑ Resting HR, ↓ HRV Dual alpha+beta action;
   robust wearable signal,
   widely prescribed
   Enalapril / Lisinopril ACE Inhibitor HRV variation, SpO2
   pattern
   Affects heart rate
   variability; monitorable with
   Apple Watch sensors
   Initial model priority: Metoprolol and Carvedilol (beta-blockers), as they produce the
   clearest and most measurable physiological signals on consumer wearables, enabling
   rapid validation of the ML pipeline before expanding to other drug classes.
5. AI Model Architecture
   5.1 Model A — Adherence Prediction (Classification)
   Predicts, before a dose is missed, the patient's non-adherence risk level (low / medium /
   high). Uses Gradient Boosted Trees (XGBoost/LightGBM) as the primary model with
   Logistic Regression as an interpretable baseline. Trained on 7-14 days of dispenser
   event patterns, time-of-day, day-of-week, regularity score, and patient cluster label. Class
   imbalance addressed via SMOTE oversampling and threshold tuning to optimize recall
   on the non-adherent class.
   5.2 Model B — Health Deterioration Detection (Time Series Anomaly
   Detection)
   Detects when a patient's vital signs deviate from their personal baseline in ways
   consistent with sustained non-adherence. Uses an LSTM Autoencoder trained on vital
   sign windows during periods of confirmed adherence — reconstruction error increases
   as vitals diverge. Statistical alternative: anomaly detection on ARIMA residuals for
   interpretability.
   5.3 Model Integration — Closing the Clinical Loop
   Losartan / Valsartan Angiotensin
   Receptor Blocker
   (ARB)
   HRV pattern, nocturnal HR Widely prescribed drug
   class; documented HRV
   effect on non-adherence
   Amlodipine Calcium channel
   blocker
   Mild ↑ resting HR, SpO2 Vasodilator with subtler
   signal — challenging and
   valuable for model
   robustness
   Hydrochlorothiazide Thiazide diuretic SpO2 pattern, activity level Frequently combined with
   other antihypertensives;
   important for combination
   therapy cases
   The key differentiator is cross-referencing both models: Ami does not just report 'you
   missed a dose' — it reports 'you have missed doses and your vitals are showing the
   effect.' This closes the clinical feedback loop in a way no existing system does.
6. Evaluation Strategy
   • Temporal train/test split — no future data leakage
   • Patient-level cross-validation — no patient appears in both train and test sets
   • Comparison against a naive rule-based baseline ('alert if dose is 2+ hours late')
   • Classification metrics: Precision, Recall, F1-score, AUC-ROC, AUC-PR
   • Anomaly detection metrics: time-to-detection after non-adherence onset, false positive
   rate
   • A/B testing framework: AI adaptive reminders vs. fixed-schedule reminders for real-world
   validation
7. Deployment Architecture
   • Edge layer: vital sign aggregation on the wearable device
   • Cloud layer: ML inference pipeline with model drift detection
   • Dashboard: clinician and caregiver interface with actionable risk alerts
   • Sequential escalation policy: gentle nudge → caregiver alert → clinician flag, triggered by
   model confidence and patient response history
   • Compliance: IRB approval, HIPAA compliance, and informed consent are recognized as
   mandatory requirements for real-world deployment

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MIT thesis (TCC) on AI/ML for medication adherence monitoring in seniors on antihypertensive therapy. The product is called **Ami**. It fuses IoT pill dispenser events, Apple Watch vitals, and patient history to predict missed doses and detect health deterioration.

The current deliverable is a **Streamlit proof-of-concept** that simulates the full pipeline with rule-based models standing in for production ML.

## Running the App

```bash
pip install -r requirements.txt
streamlit run app/main.py
```

The app runs on `localhost:8501` by default. No tests, linter, or build step exist yet.

## Architecture

**Two-model pipeline** with a shared intervention engine:

1. **Model A -- Adherence Risk** (`app/engine/adherence_model.py`): Rule-based classifier on 7-day dispenser events. Outputs risk level (low/medium/high) + confidence. Production target: XGBoost/LightGBM.
2. **Model B -- Health Deterioration** (`app/engine/deterioration_model.py`): Anomaly scoring on 8-hour vital sign windows against personal baselines, weighted by medication signal strength. Production target: LSTM autoencoder.
3. **Intervention Engine** (`app/engine/intervention.py`): Static 3x4 lookup matrix crossing risk level with vital alert level. Outputs: none / reminder / caregiver_alert / clinician_flag.

### Module Layout

- `app/models/` -- Dataclasses: `PatientProfile`, `VitalReading`, `DispenserEvent`, `AdherencePrediction`, `DeteriorationDetection`, `CombinedPrediction`
- `app/config.py` -- `MedicationProfile` definitions (6 antihypertensives with pharmacokinetic parameters), vital sign baselines, simulation constants
- `app/generators/` -- Synthetic data: patient personas, vital sign time series with medication-driven drift, dispenser event sequences
- `app/engine/` -- The three model/decision components described above
- `app/ui/` -- Streamlit rendering: sidebar, charts (Plotly), dispenser timeline, prediction panel, scenario controls, event log
- `app/state.py` -- Session state management; `initialize_state()` bootstraps 7 days of baseline data, `advance_scenario()` steps the simulation forward by 8 hours
- `app/pages/2_Model_Details.py` -- Technical documentation page (data pipeline diagram, class diagram, model specs, intervention matrix)

### Data Flow per Simulation Step

`advance_scenario()` in `state.py` orchestrates each tick:
1. Generate a dispenser event (opened/missed) based on scenario
2. Generate 8 hourly vital readings with drift proportional to consecutive missed doses
3. Run Model A on full dispenser history
4. Run Model B on recent vitals window
5. Combine via intervention matrix
6. Append to session state and event log

### Key Design Decisions

- **Medication signal strength** drives how detectable non-adherence is: beta-blockers (strong, weight=1.0) produce large HR changes; calcium channel blockers (subtle, weight=0.4) produce small ones. This is central to Model B's anomaly scoring.
- **Personal baselines** per patient rather than population norms, because inter-individual vital sign variance far exceeds medication-induced changes.
- **Drift factor** = consecutive_missed / (washout_days x doses_per_day), capped at 1.0. This simulates pharmacokinetic washout.

## Key Documents

- `docs/two-pager.md` -- Full project proposal
- `docs/research.md` -- Literature review on AI/ML for medication adherence
- `docs/business-plan.md` -- Business plan
- `docs/medicine.md` -- Medical reference

from typing import List

import plotly.graph_objects as go
import streamlit as st

from app.models.dispenser import DispenserEvent
from app.models.patient import PatientProfile
from app.models.vitals import VitalReading


def _make_chart(
    vitals: List[VitalReading],
    dispenser_events: List[DispenserEvent],
    attr: str,
    label: str,
    unit: str,
    baseline: float,
    band: float,
) -> go.Figure:
    timestamps = [v.timestamp for v in vitals]
    values = [getattr(v, attr) for v in vitals]

    fig = go.Figure()

    # Baseline band
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=[baseline + band] * len(timestamps),
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=[baseline - band] * len(timestamps),
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(0, 180, 0, 0.1)",
            name="Baseline range",
            hoverinfo="skip",
        )
    )

    fig.add_hline(y=baseline, line_dash="dash", line_color="gray", opacity=0.5)

    # Dose event markers
    for event in dispenser_events:
        color = "green" if event.status == "opened" else "red"
        dash = "dot"
        fig.add_vline(
            x=event.timestamp,
            line_dash=dash,
            line_color=color,
            opacity=0.3,
        )

    # Actual vital values
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=values,
            mode="lines",
            name=label,
            line=dict(color="#1f77b4", width=2),
        )
    )

    fig.update_layout(
        title=f"{label} ({unit})",
        xaxis_title="",
        yaxis_title=unit,
        height=280,
        margin=dict(l=40, r=20, t=60, b=30),
        legend=dict(orientation="h", yanchor="top", y=-0.15),
    )

    return fig


def render_vitals_charts(
    vitals: List[VitalReading],
    patient: PatientProfile,
    dispenser_events: List[DispenserEvent],
) -> None:
    if not vitals:
        st.info("No vital sign data yet.")
        return

    st.caption(
        "Green dashed lines = dose taken. Red dashed lines = dose missed. "
        "Green shaded band = personal baseline range."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        fig_hr = _make_chart(vitals, dispenser_events, "resting_hr_bpm", "Resting Heart Rate", "bpm", patient.baseline_hr, 5)
        st.plotly_chart(fig_hr, use_container_width=True)

    with col2:
        fig_hrv = _make_chart(vitals, dispenser_events, "hrv_sdnn_ms", "Heart Rate Variability", "ms", patient.baseline_hrv, 8)
        st.plotly_chart(fig_hrv, use_container_width=True)

    with col3:
        fig_spo2 = _make_chart(vitals, dispenser_events, "spo2_pct", "Blood Oxygen Saturation", "%", patient.baseline_spo2, 1.0)
        st.plotly_chart(fig_spo2, use_container_width=True)

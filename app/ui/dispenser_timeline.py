from typing import List

import plotly.graph_objects as go
import streamlit as st

from app.models.dispenser import DispenserEvent

COMPARTMENT_LABELS = {
    "AM-1": "Morning Dose",
    "PM-1": "Evening Dose",
}


def render_dispenser_timeline(events: List[DispenserEvent]) -> None:
    if not events:
        st.info("No dispenser events yet.")
        return

    opened = [e for e in events if e.status == "opened"]
    missed = [e for e in events if e.status == "missed"]

    fig = go.Figure()

    if opened:
        fig.add_trace(
            go.Scatter(
                x=[e.timestamp for e in opened],
                y=[1] * len(opened),
                mode="markers",
                marker=dict(color="green", size=12, symbol="circle"),
                name="Dose taken",
                text=[
                    f"{COMPARTMENT_LABELS.get(e.compartment_id, e.compartment_id)} "
                    f"at {e.timestamp.strftime('%b %d, %H:%M')}"
                    for e in opened
                ],
                hoverinfo="text",
            )
        )

    if missed:
        fig.add_trace(
            go.Scatter(
                x=[e.timestamp for e in missed],
                y=[1] * len(missed),
                mode="markers",
                marker=dict(color="red", size=12, symbol="x"),
                name="Dose missed",
                text=[
                    f"{COMPARTMENT_LABELS.get(e.compartment_id, e.compartment_id)} "
                    f"missed at {e.scheduled_time.strftime('%b %d, %H:%M')}"
                    for e in missed
                ],
                hoverinfo="text",
            )
        )

    fig.update_layout(
        height=150,
        margin=dict(l=40, r=20, t=10, b=30),
        yaxis=dict(visible=False, range=[0.5, 1.5]),
        xaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    st.plotly_chart(fig, use_container_width=True)

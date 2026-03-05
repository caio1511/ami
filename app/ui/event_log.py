from datetime import datetime
from typing import Dict, List

import pandas as pd
import streamlit as st

INTERVENTION_LABELS = {
    "none": "None",
    "reminder": "Reminder",
    "caregiver_alert": "Caregiver Alert",
    "clinician_flag": "Clinician Flag",
}


def _format_time(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%b %d, %H:%M")
    except (ValueError, TypeError):
        return str(iso_str)


def render_event_log(event_log: List[Dict]) -> None:
    if not event_log:
        st.info("No events yet.")
        return

    rows = list(reversed(event_log))
    for row in rows:
        if "time" in row:
            row["time"] = _format_time(row["time"])
        if "intervention" in row:
            row["intervention"] = INTERVENTION_LABELS.get(row["intervention"], row["intervention"])

    df = pd.DataFrame(rows)

    column_config = {}
    if "intervention" in df.columns:
        column_config["intervention"] = st.column_config.TextColumn("Intervention")
    if "anomaly" in df.columns:
        column_config["anomaly"] = st.column_config.NumberColumn("Anomaly", format="%.3f")

    st.dataframe(df, use_container_width=True, hide_index=True, column_config=column_config)

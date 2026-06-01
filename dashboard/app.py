import sys
sys.path.insert(0, '.')
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import pandas as pd
import numpy as np
from collections import defaultdict
from analytics.aggregator import compute_analytics, load_events
from analytics.anomaly import detect_anomalies

st.set_page_config(
    page_title="Purplle Store Intelligence",
    page_icon="🏪",
    layout="wide"
)

# Load data
@st.cache_data
def get_data():
    events = load_events()
    analytics = compute_analytics(events)
    anomalies = detect_anomalies(events, crowd_threshold=3)
    return events, analytics, anomalies

events, analytics, anomalies = get_data()

# Header
st.title("🏪 Purplle Store Intelligence Dashboard")
st.markdown("**Brigade Road Store — Real-time CCTV Analytics**")
st.divider()

# Top metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Detections", analytics["total_detections"])
col2.metric("Unique People", analytics["unique_tracks"])
col3.metric("Cameras Active", len([c for c in analytics["per_camera"].values() if c["total"] > 0]))
col4.metric("Anomalies Found", len(anomalies))

st.divider()

# Row 2: Zone footfall + dwell time
col1, col2 = st.columns(2)

with col1:
    st.subheader("📍 Zone Footfall")
    zone_data = analytics["zone_footfall"]
    df_zone = pd.DataFrame({
        "Zone": list(zone_data.keys()),
        "Count": list(zone_data.values())
    }).sort_values("Count", ascending=False)
    fig = px.bar(df_zone, x="Zone", y="Count",
                 color="Count", color_continuous_scale="Reds",
                 title="People Count per Zone")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("⏱️ Avg Dwell Time (seconds)")
    dwell_data = analytics["zone_dwell_avg"]
    df_dwell = pd.DataFrame({
        "Zone": list(dwell_data.keys()),
        "Seconds": list(dwell_data.values())
    }).sort_values("Seconds", ascending=False)
    fig2 = px.bar(df_dwell, x="Zone", y="Seconds",
                  color="Seconds", color_continuous_scale="Blues",
                  title="Average Dwell Time per Zone")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Row 3: Per camera stats + heatmap
col1, col2 = st.columns(2)

with col1:
    st.subheader("📷 Per Camera Summary")
    cam_data = analytics["per_camera"]
    df_cam = pd.DataFrame([
        {"Camera": k, "Total Events": v["total"], "Unique People": v["unique_people"]}
        for k, v in cam_data.items()
    ])
    fig3 = px.bar(df_cam, x="Camera", y=["Total Events", "Unique People"],
                  barmode="group", title="Camera Activity Comparison")
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("🔥 Movement Heatmap")
    cam_options = [c for c in events.keys() if events[c]]
    selected_cam = st.selectbox("Select Camera", cam_options)

    if selected_cam:
        cam_events = events[selected_cam]
        grid = np.zeros((20, 20))
        for e in cam_events:
            gx = min(int(e["cx"] / (1920 / 20)), 19)
            gy = min(int(e["cy"] / (1080 / 20)), 19)
            grid[gy][gx] += 1

        fig4 = px.imshow(grid,
                         color_continuous_scale="Hot",
                         title=f"Heatmap - {selected_cam}",
                         labels={"x": "X Grid", "y": "Y Grid", "color": "Density"})
        st.plotly_chart(fig4, use_container_width=True)

st.divider()

# Row 4: Anomalies
st.subheader("🚨 Anomaly Detection")
if anomalies:
    df_anom = pd.DataFrame(anomalies)
    st.dataframe(df_anom, use_container_width=True)
    
    anom_counts = df_anom["type"].value_counts().reset_index()
    anom_counts.columns = ["Type", "Count"]
    fig5 = px.pie(anom_counts, names="Type", values="Count",
                  title="Anomaly Types Distribution")
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.info("No anomalies detected with current threshold.")

st.divider()

# Row 5: Track timeline
st.subheader("📈 Detection Timeline")
all_events_flat = []
for cam_id, evts in events.items():
    for e in evts:
        all_events_flat.append({
            "frame": e["frame"],
            "camera": cam_id,
            "track_id": e["track_id"]
        })

if all_events_flat:
    df_timeline = pd.DataFrame(all_events_flat)
    timeline = df_timeline.groupby(["frame", "camera"]).size().reset_index(name="count")
    fig6 = px.line(timeline, x="frame", y="count", color="camera",
                   title="People Count Over Time (by frame)")
    st.plotly_chart(fig6, use_container_width=True)

st.caption("Purplle Tech Challenge 2026 | Store Intelligence System")
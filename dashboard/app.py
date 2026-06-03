import sys
sys.path.insert(0, '.')
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import pandas as pd
import numpy as np
from collections import defaultdict
from analytics.aggregator import compute_analytics, load_events, compute_zone_events
from analytics.anomaly import detect_anomalies

st.set_page_config(
    page_title="Purplle Store Intelligence",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    text-align: center;
}
.stMetric {
    background-color: #f0f2f6;
    border-radius: 10px;
    padding: 10px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("🏪 Store Intelligence")
st.sidebar.markdown("**Purplle Tech Challenge 2026**")
st.sidebar.divider()
crowd_threshold = st.sidebar.slider("Anomaly Threshold (people)", 2, 10, 3)
selected_page = st.sidebar.radio("Navigate", [
    "📊 Overview",
    "🗺️ Zone Analysis",
    "🔥 Heatmap",
    "🚨 Anomalies",
    "📈 Timeline",
    "🚪 Zone Events"
])

# Load data
@st.cache_data
def get_data(threshold):
    events = load_events()
    analytics = compute_analytics(events)
    anomalies = detect_anomalies(events, crowd_threshold=threshold)
    zone_events = compute_zone_events(events)
    return events, analytics, anomalies, zone_events

events, analytics, anomalies, zone_events = get_data(crowd_threshold)

# ── PAGE 1: Overview ──────────────────────────────────────
if selected_page == "📊 Overview":
    st.title("📊 Store Intelligence Overview")
    st.markdown("**Brigade Road Purplle Store — April 10, 2026**")
    st.divider()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Detections", f"{analytics['total_detections']:,}")
    col2.metric("Unique People", analytics["unique_tracks"])
    col3.metric("Active Cameras", len([c for c in analytics["per_camera"].values() if c["total"] > 0]))
    col4.metric("Anomalies", len(anomalies))
    col5.metric("Zone Events", len(zone_events))

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📷 Per Camera Performance")
        cam_data = analytics["per_camera"]
        df_cam = pd.DataFrame([
            {"Camera": k, "Total Events": v["total"], "Unique People": v["unique_people"]}
            for k, v in cam_data.items()
        ])
        fig = px.bar(df_cam, x="Camera", y=["Total Events", "Unique People"],
                     barmode="group", color_discrete_sequence=["#667eea", "#764ba2"],
                     title="Camera Activity Comparison")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏆 Top Insights")
        zone_footfall = analytics["zone_footfall"]
        top_zone = max(zone_footfall, key=zone_footfall.get)
        dwell_avg = analytics.get("zone_dwell_avg", {})
        top_dwell = max(dwell_avg, key=dwell_avg.get) if dwell_avg else "N/A"

        st.info(f"🥇 Most visited zone: **{top_zone}** ({zone_footfall[top_zone]} visits)")
        st.info(f"⏱️ Highest dwell zone: **{top_dwell}** ({dwell_avg.get(top_dwell, 0):.1f} sec avg)")
        st.info(f"📷 Busiest camera: **{max(analytics['per_camera'], key=lambda x: analytics['per_camera'][x]['total'])}**")
        st.info(f"🚨 Total anomalies: **{len(anomalies)}** detected")
        st.info(f"🚪 Zone transitions: **{len([e for e in zone_events if e['event_type']=='zone_exit'])}** exits recorded")

# ── PAGE 2: Zone Analysis ─────────────────────────────────
elif selected_page == "🗺️ Zone Analysis":
    st.title("🗺️ Zone Analysis")
    st.divider()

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
        st.subheader("⏱️ Avg Dwell Time")
        dwell_data = analytics.get("zone_dwell_avg", {})
        if dwell_data:
            df_dwell = pd.DataFrame({
                "Zone": list(dwell_data.keys()),
                "Seconds": list(dwell_data.values())
            }).sort_values("Seconds", ascending=False)
            fig2 = px.bar(df_dwell, x="Zone", y="Seconds",
                          color="Seconds", color_continuous_scale="Blues",
                          title="Average Dwell Time per Zone (seconds)")
            st.plotly_chart(fig2, use_container_width=True)

    # Zone pie chart
    st.subheader("🥧 Zone Distribution")
    df_pie = pd.DataFrame({
        "Zone": list(zone_data.keys()),
        "Count": list(zone_data.values())
    })
    fig3 = px.pie(df_pie, names="Zone", values="Count",
                  title="Footfall Distribution Across Zones",
                  color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig3, use_container_width=True)

# ── PAGE 3: Heatmap ───────────────────────────────────────
elif selected_page == "🔥 Heatmap":
    st.title("🔥 Movement Heatmap")
    st.divider()

    cam_options = [c for c in events.keys() if events[c]]
    selected_cam = st.selectbox("Select Camera", cam_options)

    if selected_cam:
        cam_events = events[selected_cam]
        grid = np.zeros((20, 20))
        for e in cam_events:
            gx = min(int(e["cx"] / (1920 / 20)), 19)
            gy = min(int(e["cy"] / (1080 / 20)), 19)
            grid[gy][gx] += 1

        fig = px.imshow(grid,
                        color_continuous_scale="Hot",
                        title=f"Movement Density Heatmap — {selected_cam}",
                        labels={"x": "X Position", "y": "Y Position", "color": "Density"})
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Detections", len(cam_events))
        col2.metric("Unique People", len(set(e["track_id"] for e in cam_events)))
        col3.metric("Peak Density", int(grid.max()))

# ── PAGE 4: Anomalies ─────────────────────────────────────
elif selected_page == "🚨 Anomalies":
    st.title("🚨 Anomaly Detection")
    st.markdown(f"Threshold: **{crowd_threshold} people** | Total anomalies: **{len(anomalies)}**")
    st.divider()

    if anomalies:
        df_anom = pd.DataFrame(anomalies)

        col1, col2 = st.columns(2)
        with col1:
            type_counts = df_anom["type"].value_counts().reset_index()
            type_counts.columns = ["Type", "Count"]
            fig = px.pie(type_counts, names="Type", values="Count",
                         title="Anomaly Types Distribution")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            if "severity" in df_anom.columns:
                sev_counts = df_anom["severity"].value_counts().reset_index()
                sev_counts.columns = ["Severity", "Count"]
                fig2 = px.bar(sev_counts, x="Severity", y="Count",
                              color="Severity",
                              color_discrete_map={"high": "red", "medium": "orange"},
                              title="Anomaly Severity Breakdown")
                st.plotly_chart(fig2, use_container_width=True)

        st.subheader("📋 Anomaly Log")
        st.dataframe(df_anom, use_container_width=True)
    else:
        st.info("No anomalies detected. Try lowering the threshold in the sidebar.")

# ── PAGE 5: Timeline ──────────────────────────────────────
elif selected_page == "📈 Timeline":
    st.title("📈 Detection Timeline")
    st.divider()

    all_flat = []
    for cam_id, evts in events.items():
        for e in evts:
            all_flat.append({
                "frame": e["frame"],
                "camera": cam_id,
                "track_id": e["track_id"]
            })

    if all_flat:
        df = pd.DataFrame(all_flat)
        timeline = df.groupby(["frame", "camera"]).size().reset_index(name="count")

        fig = px.line(timeline, x="frame", y="count", color="camera",
                      title="People Count Over Time per Camera",
                      labels={"frame": "Frame Number", "count": "People Count"})
        st.plotly_chart(fig, use_container_width=True)

        # Overall timeline
        overall = df.groupby("frame").size().reset_index(name="count")
        fig2 = px.area(overall, x="frame", y="count",
                       title="Total People Count Over Time (All Cameras)",
                       color_discrete_sequence=["#667eea"])
        st.plotly_chart(fig2, use_container_width=True)

# ── PAGE 6: Zone Events ───────────────────────────────────
elif selected_page == "🚪 Zone Events":
    st.title("🚪 Zone Entry/Exit Events")
    st.divider()

    if zone_events:
        df_ze = pd.DataFrame(zone_events)

        col1, col2, col3 = st.columns(3)
        entries = len(df_ze[df_ze["event_type"] == "zone_entry"])
        exits = len(df_ze[df_ze["event_type"] == "zone_exit"])
        col1.metric("Zone Entries", entries)
        col2.metric("Zone Exits", exits)
        col3.metric("Total Events", len(zone_events))

        st.subheader("Zone Traffic Flow")
        zone_traffic = df_ze[df_ze["event_type"] == "zone_entry"].groupby("zone").size().reset_index(name="entries")
        fig = px.bar(zone_traffic, x="zone", y="entries",
                     color="entries", color_continuous_scale="Viridis",
                     title="Zone Entry Count")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📋 Recent Zone Events")
        st.dataframe(df_ze.tail(50), use_container_width=True)
    else:
        st.info("No zone events found.")

st.sidebar.divider()
st.sidebar.caption("Purplle Tech Challenge 2026")
st.sidebar.caption("Store Intelligence System")
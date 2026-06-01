import sys
sys.path.insert(0, '.')
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from collections import defaultdict
from analytics.aggregator import compute_analytics, load_events
from analytics.anomaly import detect_anomalies
from pipeline.zone_mapper import load_zones, get_zone

app = FastAPI(
    title="Purplle Store Intelligence API",
    description="Real-time store analytics from CCTV footage",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load data once at startup
events_data = {}
analytics_cache = {}

@app.on_event("startup")
def startup():
    global events_data, analytics_cache
    path = "outputs/detection_events.json"
    if os.path.exists(path):
        events_data = load_events(path)
        analytics_cache = compute_analytics(events_data)
        print("✅ Data loaded successfully")

@app.get("/")
def root():
    return {"message": "Purplle Store Intelligence API", "status": "running"}

@app.get("/footfall/realtime")
def realtime_footfall():
    """Current people count per camera"""
    result = {}
    for cam_id, events in events_data.items():
        if events:
            last_frame = max(e["frame"] for e in events)
            current = [e for e in events if e["frame"] == last_frame]
            result[cam_id] = {
                "current_count": len(current),
                "last_frame": last_frame
            }
    total = sum(v["current_count"] for v in result.values())
    return {"cameras": result, "total_people": total}

@app.get("/footfall/summary")
def footfall_summary():
    """Overall footfall summary"""
    return {
        "total_detections": analytics_cache.get("total_detections", 0),
        "unique_people": analytics_cache.get("unique_tracks", 0),
        "per_camera": analytics_cache.get("per_camera", {})
    }

@app.get("/zones/footfall")
def zone_footfall():
    """Footfall count per store zone"""
    return {
        "zone_footfall": analytics_cache.get("zone_footfall", {}),
        "zone_dwell_avg_seconds": analytics_cache.get("zone_dwell_avg", {})
    }

@app.get("/heatmap/{camera_id}")
def heatmap(camera_id: str):
    """Get heatmap data for a specific camera"""
    if camera_id not in events_data:
        return {"error": f"Camera {camera_id} not found"}
    
    events = events_data[camera_id]
    grid = defaultdict(int)
    grid_size = 20

    for e in events:
        gx = e["cx"] // (1920 // grid_size)
        gy = e["cy"] // (1080 // grid_size)
        grid[f"{gx},{gy}"] += 1

    return {
        "camera_id": camera_id,
        "grid_size": grid_size,
        "heatmap": dict(grid),
        "total_points": len(events)
    }

@app.get("/anomalies")
def anomalies(threshold: int = 3):
    """Get detected anomalies"""
    found = detect_anomalies(events_data, crowd_threshold=threshold)
    return {
        "total": len(found),
        "anomalies": found[:50]
    }

@app.get("/cameras")
def list_cameras():
    """List all cameras and their stats"""
    result = []
    for cam_id, events in events_data.items():
        result.append({
            "camera_id": cam_id,
            "total_events": len(events),
            "unique_tracks": len(set(e["track_id"] for e in events))
        })
    return {"cameras": result}

@app.get("/dwell")
def dwell_times():
    """Average dwell time per zone"""
    return analytics_cache.get("zone_dwell_avg", {})
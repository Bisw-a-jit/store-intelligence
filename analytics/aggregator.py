import json
import os
import sys
sys.path.insert(0, '.')
from collections import defaultdict
from pipeline.zone_mapper import load_zones, get_zone

def load_events(path="outputs/detection_events.json"):
    with open(path) as f:
        return json.load(f)

def compute_zone_events(events_by_camera):
    """Generate zone entry/exit events with dwell times"""
    zones = load_zones()
    zone_events = []
    track_history = {}

    for cam_id, events in events_by_camera.items():
        for e in sorted(events, key=lambda x: x["frame"]):
            tid = e["track_id"]
            cx, cy = e["cx"], e["cy"]
            zone = get_zone(cx, cy, zones)
            key = f"{cam_id}_{tid}"
            ts = e["timestamp"]

            if key not in track_history:
                track_history[key] = {"zone": zone, "frame": e["frame"], "timestamp": ts}
                zone_events.append({
                    "event_type": "zone_entry",
                    "camera_id": cam_id,
                    "track_id": tid,
                    "zone": zone,
                    "frame": e["frame"],
                    "timestamp": ts,
                    "dwell_seconds": None
                })
            elif track_history[key]["zone"] != zone:
                dwell = (e["frame"] - track_history[key]["frame"]) / 2.0
                zone_events.append({
                    "event_type": "zone_exit",
                    "camera_id": cam_id,
                    "track_id": tid,
                    "zone": track_history[key]["zone"],
                    "frame": e["frame"],
                    "timestamp": ts,
                    "dwell_seconds": round(dwell, 2)
                })
                zone_events.append({
                    "event_type": "zone_entry",
                    "camera_id": cam_id,
                    "track_id": tid,
                    "zone": zone,
                    "frame": e["frame"],
                    "timestamp": ts,
                    "dwell_seconds": None
                })
                track_history[key] = {"zone": zone, "frame": e["frame"], "timestamp": ts}

    os.makedirs("outputs", exist_ok=True)
    with open("outputs/zone_events.json", "w") as f:
        json.dump(zone_events, f, indent=2)
    print(f"✅ Zone events saved: {len(zone_events)} events")
    return zone_events

def compute_analytics(events_by_camera):
    zones = load_zones()
    analytics = {
        "total_detections": 0,
        "per_camera": {},
        "zone_footfall": defaultdict(int),
        "zone_dwell": defaultdict(list),
        "unique_tracks": set(),
        "peak_frame": {"frame": 0, "count": 0, "camera": ""},
    }

    track_zone_entry = {}
    frame_counts = defaultdict(int)

    for cam_id, events in events_by_camera.items():
        analytics["per_camera"][cam_id] = {
            "total": len(events),
            "unique_people": len(set(e["track_id"] for e in events))
        }
        analytics["total_detections"] += len(events)

        for e in events:
            tid = e["track_id"]
            cx, cy = e["cx"], e["cy"]
            zone = get_zone(cx, cy, zones)
            analytics["zone_footfall"][zone] += 1
            analytics["unique_tracks"].add(f"{cam_id}_{tid}")
            frame_counts[f"{cam_id}_{e['frame']}"] += 1

            key = f"{cam_id}_{tid}"
            if key not in track_zone_entry:
                track_zone_entry[key] = {"zone": zone, "frame": e["frame"]}
            elif track_zone_entry[key]["zone"] != zone:
                dwell = (e["frame"] - track_zone_entry[key]["frame"]) / 2.0
                analytics["zone_dwell"][track_zone_entry[key]["zone"]].append(dwell)
                track_zone_entry[key] = {"zone": zone, "frame": e["frame"]}

    # Find peak frame
    if frame_counts:
        peak_key = max(frame_counts, key=frame_counts.get)
        analytics["peak_frame"] = {
            "camera": peak_key.split("_")[0] + "_" + peak_key.split("_")[1],
            "frame": int(peak_key.split("_")[2]) if len(peak_key.split("_")) > 2 else 0,
            "count": frame_counts[peak_key]
        }

    analytics["unique_tracks"] = len(analytics["unique_tracks"])
    analytics["zone_footfall"] = dict(analytics["zone_footfall"])
    analytics["zone_dwell_avg"] = {
        z: round(sum(v)/len(v), 2)
        for z, v in analytics["zone_dwell"].items() if v
    }
    del analytics["zone_dwell"]
    return analytics

if __name__ == "__main__":
    events = load_events()
    result = compute_analytics(events)
    zone_events = compute_zone_events(events)
    print("\n📊 STORE ANALYTICS SUMMARY")
    print(f"Total detections     : {result['total_detections']}")
    print(f"Unique people tracked: {result['unique_tracks']}")
    print(f"Peak frame           : {result['peak_frame']}")
    print(f"\nZone Footfall        : {result['zone_footfall']}")
    print(f"\nAvg Dwell (seconds)  : {result['zone_dwell_avg']}")
    print(f"\nPer Camera           : {result['per_camera']}")
    print(f"\nZone Events          : {len(zone_events)} entry/exit events")
import json
import os
from collections import defaultdict
import sys
sys.path.insert(0, '.')
from pipeline.zone_mapper import load_zones, get_zone
def load_events(path="outputs/detection_events.json"):
    with open(path) as f:
        return json.load(f)

def compute_analytics(events_by_camera):
    zones = load_zones()
    analytics = {
        "total_detections": 0,
        "per_camera": {},
        "zone_footfall": defaultdict(int),
        "zone_dwell": defaultdict(list),
        "unique_tracks": set(),
    }

    track_zone_entry = {}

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

            key = f"{cam_id}_{tid}"
            if key not in track_zone_entry:
                track_zone_entry[key] = {"zone": zone, "frame": e["frame"]}
            elif track_zone_entry[key]["zone"] != zone:
                dwell = (e["frame"] - track_zone_entry[key]["frame"]) / 2.0
                analytics["zone_dwell"][track_zone_entry[key]["zone"]].append(dwell)
                track_zone_entry[key] = {"zone": zone, "frame": e["frame"]}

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
    print("\n📊 STORE ANALYTICS SUMMARY")
    print(f"Total detections     : {result['total_detections']}")
    print(f"Unique people tracked: {result['unique_tracks']}")
    print(f"\nZone Footfall        : {result['zone_footfall']}")
    print(f"\nAvg Dwell (seconds)  : {result['zone_dwell_avg']}")
    print(f"\nPer Camera           : {result['per_camera']}")
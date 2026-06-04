import json
import uuid
from datetime import datetime
import sys
sys.path.insert(0, '.')
from pipeline.zone_mapper import load_zones, get_zone

def convert_to_jsonl():
    # Load detection events
    with open("outputs/detection_events.json") as f:
        events_by_camera = json.load(f)

    zones = load_zones()
    jsonl_lines = []

    for cam_id, events in events_by_camera.items():
        for e in events:
            zone = get_zone(e["cx"], e["cy"], zones)
            
            # Build event following JSONL schema
            event = {
                "event_id": str(uuid.uuid4()),
                "event_type": "person_detected",
                "timestamp": e["timestamp"],
                "camera_id": cam_id,
                "track_id": int(e["track_id"]),
                "zone": zone,
                "bbox": {
                    "x1": round(e["bbox"][0], 1),
                    "y1": round(e["bbox"][1], 1),
                    "x2": round(e["bbox"][2], 1),
                    "y2": round(e["bbox"][3], 1)
                },
                "centroid": {
                    "cx": e["cx"],
                    "cy": e["cy"]
                },
                "confidence": e["confidence"],
                "frame_number": e["frame"],
                "is_staff": False,
                "re_entry": False,
                "metadata": {
                    "model": "yolov8n",
                    "tracker": "bytetrack",
                    "fps_sample": 2
                }
            }
            jsonl_lines.append(json.dumps(event))

    # Write JSONL file
    with open("outputs/events.jsonl", "w") as f:
        f.write("\n".join(jsonl_lines))

    print(f"✅ JSONL file created: {len(jsonl_lines)} events")
    print(f"   Saved to: outputs/events.jsonl")
    
    # Validate first 3 lines
    print("\nSample events:")
    for line in jsonl_lines[:2]:
        parsed = json.loads(line)
        print(f"  {json.dumps(parsed, indent=2)[:200]}...")

if __name__ == "__main__":
    convert_to_jsonl()
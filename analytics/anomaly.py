import json
from collections import defaultdict

def detect_anomalies(events_by_camera, crowd_threshold=8):
    anomalies = []

    for cam_id, events in events_by_camera.items():
        frames = defaultdict(list)
        for e in events:
            frames[e["frame"]].append(e["track_id"])

        # Anomaly 1: crowd surge
        for frame, track_ids in frames.items():
            count = len(track_ids)
            if count >= crowd_threshold:
                anomalies.append({
                    "type": "crowd_surge",
                    "camera_id": cam_id,
                    "frame": frame,
                    "people_count": count,
                    "severity": "high" if count >= crowd_threshold*1.5 else "medium",
                    "message": f"High crowd density: {count} people in frame"
                })

        # Anomaly 2: sudden empty
        frame_counts = [(f, len(t)) for f, t in sorted(frames.items())]
        for i in range(1, len(frame_counts)):
            prev = frame_counts[i-1][1]
            curr = frame_counts[i][1]
            if prev >= 3 and curr == 0:
                anomalies.append({
                    "type": "sudden_empty",
                    "camera_id": cam_id,
                    "frame": frame_counts[i][0],
                    "message": f"Store suddenly emptied (was {prev} people)"
                })

    return anomalies

if __name__ == "__main__":
    with open("outputs/detection_events.json") as f:
        events = json.load(f)
    anomalies = detect_anomalies(events)
    print(f"\n🚨 ANOMALIES DETECTED: {len(anomalies)}")
    for a in anomalies[:10]:
        print(f"  [{a['camera_id']}] {a['type']}: {a['message']}")
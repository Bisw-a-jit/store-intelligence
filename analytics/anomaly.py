import json
from collections import defaultdict
import numpy as np

def detect_anomalies(events_by_camera, crowd_threshold=3):
    anomalies = []

    for cam_id, events in events_by_camera.items():
        if not events:
            continue

        frames = defaultdict(list)
        for e in events:
            frames[e["frame"]].append(e["track_id"])

        frame_counts = [(f, len(t)) for f, t in sorted(frames.items())]
        counts = [c for _, c in frame_counts]

        if len(counts) < 2:
            continue

        # ML-based: Z-score anomaly detection
        mean = np.mean(counts)
        std = np.std(counts) if np.std(counts) > 0 else 1

        for frame, count in frame_counts:
            z_score = (count - mean) / std

            # Anomaly 1: crowd surge (rule-based)
            if count >= crowd_threshold:
                anomalies.append({
                    "type": "crowd_surge",
                    "camera_id": cam_id,
                    "frame": frame,
                    "people_count": count,
                    "z_score": round(float(z_score), 2),
                    "severity": "high" if count >= crowd_threshold * 1.5 else "medium",
                    "message": f"High crowd density: {count} people in frame"
                })

            # Anomaly 2: Z-score spike (ML-based)
            if z_score > 2.0 and count > mean:
                anomalies.append({
                    "type": "statistical_spike",
                    "camera_id": cam_id,
                    "frame": frame,
                    "people_count": count,
                    "z_score": round(float(z_score), 2),
                    "severity": "high" if z_score > 3.0 else "medium",
                    "message": f"Statistical spike detected (z={z_score:.2f}, count={count})"
                })

        # Anomaly 3: sudden empty
        for i in range(1, len(frame_counts)):
            prev = frame_counts[i-1][1]
            curr = frame_counts[i][1]
            if prev >= 3 and curr == 0:
                anomalies.append({
                    "type": "sudden_empty",
                    "camera_id": cam_id,
                    "frame": frame_counts[i][0],
                    "people_count": 0,
                    "z_score": 0.0,
                    "severity": "high",
                    "message": f"Store suddenly emptied (was {prev} people)"
                })

            # Anomaly 4: sudden surge (big jump)
            if curr > 0 and prev > 0:
                change = (curr - prev) / prev
                if change > 1.5:
                    anomalies.append({
                        "type": "sudden_surge",
                        "camera_id": cam_id,
                        "frame": frame_counts[i][0],
                        "people_count": curr,
                        "z_score": round(float((curr - mean) / std), 2),
                        "severity": "medium",
                        "message": f"Sudden crowd increase: {prev} → {curr} people"
                    })

    return anomalies

if __name__ == "__main__":
    with open("outputs/detection_events.json") as f:
        events = json.load(f)
    anomalies = detect_anomalies(events)
    types = {}
    for a in anomalies:
        types[a["type"]] = types.get(a["type"], 0) + 1
    print(f"\n🚨 ANOMALIES DETECTED: {len(anomalies)}")
    print(f"   By type: {types}")
    for a in anomalies[:5]:
        print(f"  [{a['camera_id']}] {a['type']} (severity={a['severity']}): {a['message']}")
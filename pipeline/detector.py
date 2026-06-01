import cv2
import supervision as sv
from ultralytics import YOLO
import numpy as np
import json
import os
from datetime import datetime

# Load YOLO model (downloads automatically first time ~6MB)
model = YOLO("yolov8n.pt")
tracker = sv.ByteTrack()

def process_video(video_path, camera_id="cam_01", sample_fps=2):
    """
    Process a video file and detect + track all persons.
    Returns list of events for each frame.
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"❌ Cannot open video: {video_path}")
        return []

    video_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / video_fps
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"\n📹 Processing: {video_path}")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {video_fps:.1f} | Frames: {total_frames} | Duration: {duration:.1f}s")

    frame_interval = max(1, int(video_fps / sample_fps))
    all_events = []
    frame_idx = 0
    processed = 0

    # Output video writer
    os.makedirs("outputs/annotated", exist_ok=True)
    out_path = f"outputs/annotated/{camera_id}_annotated.mp4"
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(out_path, fourcc, sample_fps, (width, height))

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval == 0:
            # Run YOLO detection (person class = 0)
            results = model(frame, classes=[0], verbose=False)[0]
            detections = sv.Detections.from_ultralytics(results)
            
            # Run ByteTrack tracker
            detections = tracker.update_with_detections(detections)

            # Annotate frame
            box_annotator = sv.BoxAnnotator()
            label_annotator = sv.LabelAnnotator()
            
            labels = [f"ID:{tid}" for tid in detections.tracker_id] if detections.tracker_id is not None else []
            
            annotated = box_annotator.annotate(frame.copy(), detections)
            annotated = label_annotator.annotate(annotated, detections, labels)
            out.write(annotated)

            # Build events for this frame
            timestamp = datetime.now().isoformat()
            person_count = len(detections)

            if detections.tracker_id is not None:
                for i, tracker_id in enumerate(detections.tracker_id):
                    bbox = detections.xyxy[i].tolist()
                    cx = int((bbox[0] + bbox[2]) / 2)
                    cy = int((bbox[1] + bbox[3]) / 2)
                    confidence = float(detections.confidence[i]) if detections.confidence is not None else 0.0

                    event = {
                        "frame": frame_idx,
                        "timestamp": timestamp,
                        "camera_id": camera_id,
                        "track_id": int(tracker_id),
                        "cx": cx,
                        "cy": cy,
                        "bbox": [round(x, 1) for x in bbox],
                        "confidence": round(confidence, 3)
                    }
                    all_events.append(event)

            processed += 1
            if processed % 20 == 0:
                print(f"   ⏳ Processed {processed} frames, current people count: {person_count}")

        frame_idx += 1

    cap.release()
    out.release()
    print(f"   ✅ Done! Total events: {len(all_events)}")
    print(f"   💾 Annotated video saved: {out_path}")
    return all_events


def process_all_videos():
    """Process all videos in data/videos/ folder"""
    video_dir = "data/videos"
    all_events = {}

    video_files = [f for f in os.listdir(video_dir) if f.endswith(".mp4")]
    print(f"Found {len(video_files)} video(s): {video_files}")

    for i, video_file in enumerate(video_files):
        camera_id = f"cam_{i+1:02d}"
        video_path = os.path.join(video_dir, video_file)
        events = process_video(video_path, camera_id=camera_id)
        all_events[camera_id] = events

    # Save all events to JSON
    os.makedirs("outputs", exist_ok=True)
    output_path = "outputs/detection_events.json"
    with open(output_path, "w") as f:
        json.dump(all_events, f, indent=2)
    
    print(f"\n✅ All events saved to {output_path}")
    print(f"   Total cameras processed: {len(all_events)}")
    total = sum(len(v) for v in all_events.values())
    print(f"   Total detection events: {total}")
    return all_events


if __name__ == "__main__":
    process_all_videos()
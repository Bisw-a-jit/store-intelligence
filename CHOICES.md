# CHOICES.md — Engineering Decision Log

## 1. Model Selection

### Detection Model: YOLOv8n

| Option | Speed | Accuracy | Setup |
|--------|-------|----------|-------|
| YOLOv8n ✅ | Fast | Good | Simple |
| YOLOv8m | Medium | Better | Simple |
| Faster-RCNN | Slow | Best | Complex |
| YOLOv5 | Fast | Good | Simple |

**Choice**: YOLOv8n
**Reason**: Fastest inference on CPU, good accuracy for person detection,
single pip install via ultralytics, active community support.
**Trade-off**: Slightly lower accuracy than larger models, acceptable for
store analytics where exact count matters more than pixel-perfect boxes.

### Tracking Model: ByteTrack

| Option | Re-ID Model Needed | Speed | Accuracy |
|--------|-------------------|-------|----------|
| ByteTrack ✅ | No | Fast | High |
| DeepSORT | Yes | Slow | High |
| StrongSORT | Yes | Medium | Higher |
| SORT | No | Fastest | Lower |

**Choice**: ByteTrack
**Reason**: No separate re-identification model required, excellent
performance in crowded scenes, integrated directly in supervision library.
**Trade-off**: Less accurate re-entry detection vs appearance-based trackers.

---

## 2. Schema Design

### Event Schema Decisions

**event_id**: UUID4 for global uniqueness across cameras and sessions.

**event_type**: String enum — person_detected, zone_entry, zone_exit, anomaly.
Extensible for future event types without schema changes.

**timestamp**: ISO 8601 format for timezone compatibility and human readability.

**bbox format**: Separate x1, y1, x2, y2 fields instead of array — more
explicit and self-documenting for API consumers.

**is_staff flag**: Boolean placeholder for future staff exclusion logic.
Allows schema to remain stable when exclusion is implemented.

**re_entry flag**: Boolean to track returning customers within a session.
Supports customer journey analytics.

**metadata object**: Flexible JSON object for model version, tracker settings,
FPS sample rate — enables reproducibility and debugging.

### JSONL vs JSON

**Choice**: JSONL (JSON Lines)
**Reason**: Streaming-friendly, one event per line, easy to append without
loading entire file, compatible with log processing tools like Spark/Kafka.
**Trade-off**: Less human-readable than pretty-printed JSON.

---

## 3. API Architecture Decisions

### Framework: FastAPI

**Choice**: FastAPI over Flask/Django
**Reason**:
- Auto-generates OpenAPI/Swagger documentation
- Pydantic models for request/response validation
- Async support for future real-time endpoints
- Type hints throughout = better code quality

### Endpoint Design

**GET over POST for analytics**: Analytics queries are read-only and
idempotent — GET is semantically correct and enables browser caching.

**Query parameters over request body**: Simple filters (threshold, camera_id)
as query params make APIs easy to test directly in browser and Swagger UI.

**Nested response structure**: 
```json
{"cameras": {...}, "total_people": 47}
```
Over flat structure for extensibility without breaking changes.

### Data Loading Strategy

**Startup loading**: Events loaded once at API startup into memory.
**Reason**: Dataset is small (2513 events), in-memory analytics is 
microseconds vs milliseconds for file I/O on every request.
**Production**: Would use TimescaleDB with indexed queries.

### Zone Naming Convention

Snake_case zone names (skincare, trial_room) chosen over:
- CamelCase: Less readable in JSON
- Spaces: URL encoding issues in query params
- IDs: Less human-readable in API responses

---

## 4. Dashboard Decisions

### Framework: Streamlit over Gradio/Dash

**Choice**: Streamlit
**Reason**: Fastest development cycle, native Python, excellent Plotly
integration, built-in caching with @st.cache_data.
**Trade-off**: Less customizable CSS than Dash, not ideal for production
web apps but perfect for analytics dashboards.

### 6-Page Navigation

Separate pages chosen over single scrolling page:
- Faster initial load (only renders active page)
- Cleaner mental model for each analysis type
- Sidebar navigation mirrors enterprise BI tools

### Heatmap Grid Size: 20x20

**Choice**: 20x20 grid (400 cells)
**Reason**: Sufficient resolution for 1920x1080 frame (96x54 px per cell),
computationally trivial, renders quickly in Plotly.
**Trade-off**: Lower resolution than pixel-level heatmap.

---

## 5. Anomaly Detection Decisions

### Hybrid Approach: Rules + Statistics

**Rule-based thresholds**:
- Crowd surge: count >= threshold (configurable, default 3)
- Sudden empty: count drops from 3+ to 0

**Statistical Z-score**:
- Spike detection: Z-score > 2.0 standard deviations above mean
- Per-camera baseline computed from frame count distribution

**Why hybrid**: Rules catch obvious operational events (crowds, empty store).
Z-score catches subtle statistical anomalies that rules would miss.

**Configurable threshold**: Exposed as API parameter and dashboard slider
so store managers can tune sensitivity without code changes.
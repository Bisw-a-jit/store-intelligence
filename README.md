# 🏪 Purplle Store Intelligence System
### Purplle Tech Challenge 2026 — Round 2

An end-to-end AI-powered Store Intelligence System built from raw CCTV footage.

---

## 🚀 What This System Does

- **Detects and tracks** every person in the store using YOLOv8 + ByteTrack
- **Maps movements** to named store zones (skincare, makeup, checkout, etc.)
- **Computes analytics** — footfall, dwell time, unique visitors per zone
- **Detects anomalies** — crowd surges, sudden empty store
- **Serves real-time APIs** via FastAPI
- **Visualizes everything** in a live Streamlit dashboard

---

## 📊 Results on Brigade Road Store (April 10, 2026)

| Metric | Value |
|--------|-------|
| Total detections | 2,513 |
| Unique people tracked | 79 |
| Cameras processed | 5 |
| Most visited zone | General Area (1,211 hits) |
| Highest dwell zone | Entrance (184 sec avg) |

---

## 🏗️ Architecture
CCTV Videos → YOLOv8 Detection → ByteTrack Tracking → Zone Mapping → Event JSON → Analytics Engine → FastAPI → Streamlit Dashboard

### Tech Stack
- **Detection**: YOLOv8n (Ultralytics)
- **Tracking**: ByteTrack (Supervision)
- **Zone Mapping**: Shapely polygons
- **API**: FastAPI + Uvicorn
- **Dashboard**: Streamlit + Plotly
- **Anomaly Detection**: Rule-based (crowd surge, sudden empty)
- **Data**: JSON event store

---

## 📁 Project Structure
store-intelligence/
├── pipeline/
│   ├── detector.py
│   ├── zone_mapper.py
│   └── init.py
├── events/
│   ├── schema.py
│   └── init.py
├── analytics/
│   ├── aggregator.py
│   ├── anomaly.py
│   └── init.py
├── api/
│   ├── main.py
│   └── init.py
├── dashboard/
│   └── app.py
├── data/
│   ├── Brigade_Bangalore.csv
│   └── store_layout.xlsx
├── outputs/
│   └── detection_events.json
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md

---

## ⚡ Quick Start

```bash
# 1. Clone repo
git clone <your-repo-url>
cd store-intelligence

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run detection pipeline
python pipeline/detector.py

# 5. Start API
uvicorn api.main:app --reload --port 8000

# 6. Start Dashboard
streamlit run dashboard/app.py
```

---

## 🔌 API Endpoints

| Endpoint | Description |
|----------|-------------|
| GET / | Health check |
| GET /footfall/realtime | Current headcount per camera |
| GET /footfall/summary | Overall footfall summary |
| GET /zones/footfall | Footfall and dwell per zone |
| GET /heatmap/{camera_id} | Heatmap grid data |
| GET /anomalies | Detected anomalies |
| GET /cameras | Camera list and stats |
| GET /dwell | Dwell times per zone |

Full interactive docs: http://localhost:8000/docs

---

## 🏛️ Architecture Decisions

| Decision | Choice | Reason |
|----------|--------|--------|
| Detection model | YOLOv8n | Fast, accurate, easy to use |
| Tracker | ByteTrack | Best accuracy for crowded scenes |
| API framework | FastAPI | Auto docs, async, Pydantic validation |
| Dashboard | Streamlit | Fastest to build, interactive |
| Storage | JSON files | Simple, no DB setup needed |
| Zone mapping | Shapely polygons | Precise geometric containment |

---

## 🔍 Key Findings from Store Data

- **CAM 02** was busiest with 1,209 detections and 37 unique people
- **General area** had highest footfall (1,211 visits)
- **Entrance zone** had surprisingly high dwell time (184 seconds avg)
- **Checkout zone** had 92 seconds avg dwell — indicates queue formation
- **475 crowd surge anomalies** detected across all cameras
- **CAM 04** had zero detections — possible camera malfunction or empty zone

---

## 🚨 Anomaly Detection

Two types of anomalies are detected:

1. **Crowd Surge** — when 3 or more people appear in same frame
   - Severity: Medium (3-4 people), High (5+ people)
2. **Sudden Empty** — when store goes from 3+ people to 0 instantly
   - Indicates possible evacuation or closing time

---

## 🐳 Docker

```bash
docker-compose up --build
```

- API runs on: http://localhost:8000
- Dashboard runs on: http://localhost:8501

---

## 📝 Notes

- Video files are excluded from repository (too large)
- Detection runs at 2 FPS sampling for efficiency
- Zone coordinates are proportional to frame size (1920x1080)
- All detections saved to outputs/detection_events.json
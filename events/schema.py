from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

class DetectionEvent(BaseModel):
    event_id: str = ""
    event_type: str = "detection"
    timestamp: str = ""
    camera_id: str = ""
    track_id: int = 0
    zone: str = "unknown"
    cx: int = 0
    cy: int = 0
    bbox: list = []
    confidence: float = 0.0
    dwell_seconds: Optional[float] = None

    def __init__(self, **data):
        super().__init__(**data)
        if not self.event_id:
            self.event_id = str(uuid.uuid4())
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()
"""
Vehicle Detector (YOLO version)
=================================
Har frame par YOLOv8 se vehicles (car, motorcycle, bus, truck) detect
karta hai, phir check karta hai ke har detected vehicle kis parking
slot ke andar (kitna overlap) aata hai. Agar overlap threshold se zyada
ho -> woh slot Occupied hai.

Pehli dafa chalane par ultralytics khud yolov8n.pt (COCO-pretrained
model, ~6MB) download karega -- internet chahiye hoga.
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config  # noqa: E402

# COCO class IDs for vehicles we care about
VEHICLE_CLASS_IDS = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}


class VehicleDetector:
    def __init__(self, model_path=None, confidence=None):
        from ultralytics import YOLO

        model_path = model_path or config.YOLO_MODEL_PATH
        self.confidence = confidence or config.YOLO_CONFIDENCE

        if not os.path.exists(model_path):
            model_path = "yolov8n.pt"

        self.model = YOLO(model_path)

    def detect_vehicles(self, frame):
        img_size = getattr(config, "YOLO_IMAGE_SIZE", 640)
        results = self.model(frame, imgsz=img_size, conf=self.confidence, iou=0.4, verbose=False)[0]
        detections = []

        for box in results.boxes:
            cls_id = int(box.cls[0])
            if cls_id not in VEHICLE_CLASS_IDS:
                continue

            conf = float(box.conf[0])
            if conf < self.confidence:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            detections.append((x1, y1, x2, y2, VEHICLE_CLASS_IDS[cls_id], conf))

        return detections

    @staticmethod
    def _overlap_fraction(slot, vehicle_box):
        sx, sy, sw, sh = slot["x"], slot["y"], slot["w"], slot["h"]
        sx2, sy2 = sx + sw, sy + sh
        vx1, vy1, vx2, vy2, _, _ = vehicle_box

        ix1, iy1 = max(sx, vx1), max(sy, vy1)
        ix2, iy2 = min(sx2, vx2), min(sy2, vy2)

        if ix2 <= ix1 or iy2 <= iy1:
            return 0.0

        intersection = (ix2 - ix1) * (iy2 - iy1)
        slot_area = sw * sh
        return intersection / slot_area if slot_area > 0 else 0.0

    def detect_all(self, frame, slots):
        vehicles = self.detect_vehicles(frame)
        results = {}

        for slot in slots:
            occupied = any(
                self._overlap_fraction(slot, v) >= config.YOLO_OVERLAP_THRESHOLD
                for v in vehicles
            )
            results[slot["id"]] = "Occupied" if occupied else "Available"

        return results, vehicles
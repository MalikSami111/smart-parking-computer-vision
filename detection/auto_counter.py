"""
Auto Counter Module
=====================
Manual slot-selection ke bagair kaam karta hai. Har frame mein YOLO se
saari cars/bikes/trucks count karta hai, aur config mein diye gaye
TOTAL_PARKING_SLOTS mein se occupied/available nikal deta hai.

    Occupied  = detected vehicles ki count (max TOTAL_PARKING_SLOTS tak capped)
    Available = TOTAL_PARKING_SLOTS - Occupied
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config  # noqa: E402
from detection.vehicle_detector import VehicleDetector  # noqa: E402


class AutoCounter:
    def __init__(self, total_slots=None):
        self.total_slots = total_slots or config.TOTAL_PARKING_SLOTS
        self.detector = VehicleDetector()

    def analyze(self, frame):
        """
        Returns:
            summary: {"total": int, "occupied": int, "available": int}
            vehicles: list of (x1, y1, x2, y2, class_name, confidence)
        """
        vehicles = self.detector.detect_vehicles(frame)

        occupied = min(len(vehicles), self.total_slots)
        available = max(self.total_slots - occupied, 0)

        summary = {
            "total": self.total_slots,
            "occupied": occupied,
            "available": available,
        }
        return summary, vehicles
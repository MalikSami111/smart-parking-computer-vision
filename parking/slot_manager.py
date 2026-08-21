"""
Parking Slot Module
====================
Stores parking slot coordinates (x, y, width, height) and
provides load/save helpers using a JSON file, so slots only
need to be defined once per camera view.
"""

import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config  # noqa: E402


class SlotManager:
    def __init__(self, json_path=None):
        json_path = json_path or config.SLOTS_JSON
        self.json_path = json_path
        self.slots = []  # list of dicts: {"id": 1, "x":.., "y":.., "w":.., "h":..}

    def load(self):
        if os.path.exists(self.json_path):
            with open(self.json_path, "r") as f:
                self.slots = json.load(f)
        return self.slots

    def save(self):
        os.makedirs(os.path.dirname(self.json_path), exist_ok=True)
        with open(self.json_path, "w") as f:
            json.dump(self.slots, f, indent=2)

    def set_slots_from_rects(self, rects):
        """rects: list of (x, y, w, h) tuples -> stored with auto IDs."""
        self.slots = [
            {"id": i + 1, "x": x, "y": y, "w": w, "h": h}
            for i, (x, y, w, h) in enumerate(rects)
        ]
        self.save()

    def total(self):
        return len(self.slots)

"""
Detection Module (OpenCV version)
==================================
For each parking slot, crop the region from the current frame and
decide Occupied / Available using simple, fast image processing:

    1. Convert crop to grayscale
    2. Blur to remove noise
    3. Adaptive threshold -> binary image
    4. Count non-zero ("white") pixels
    5. If count > threshold -> car's edges/texture present -> Occupied
       else                 -> mostly flat/empty surface   -> Available

This is the recommended Phase-1/2/3 approach from the project plan.
Swap this module for the YOLO version later without touching app.py.
"""

import cv2
import numpy as np


class SlotDetector:
    def __init__(self, area_ratio_threshold=0.035, pixel_threshold=None):
        """
        area_ratio_threshold: fraction of a slot's pixel area that must show
            "edge/texture" activity to count as Occupied (default 3.5%).
            Using a ratio (instead of a fixed pixel count) keeps detection
            consistent even when slots have different sizes.
        pixel_threshold: optional legacy override -- if given, this exact
            pixel count is used instead of the ratio (kept for backward
            compatibility with earlier configs).
        """
        self.area_ratio_threshold = area_ratio_threshold
        self.pixel_threshold = pixel_threshold

    def is_occupied(self, frame, slot):
        x, y, w, h = slot["x"], slot["y"], slot["w"], slot["h"]
        crop = frame[y:y + h, x:x + w]

        if crop.size == 0:
            return False

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 1)
        thresh = cv2.adaptiveThreshold(
            blurred, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 25, 16
        )
        thresh = cv2.medianBlur(thresh, 5)

        non_zero_count = cv2.countNonZero(thresh)

        if self.pixel_threshold is not None:
            return non_zero_count > self.pixel_threshold

        slot_area = w * h
        return slot_area > 0 and (non_zero_count / slot_area) > self.area_ratio_threshold

    def detect_all(self, frame, slots):
        """Returns dict {slot_id: 'Occupied' | 'Available'}"""
        results = {}
        for slot in slots:
            occupied = self.is_occupied(frame, slot)
            results[slot["id"]] = "Occupied" if occupied else "Available"
        return results

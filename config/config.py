"""
Central Configuration
======================
Sara project isi file se control hota hai. Yahan values change karein,
baqi code mein kuch change karne ki zaroorat nahi.
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- VIDEO SOURCE ----------------
# 0                     -> laptop/USB webcam
# "videos/parking.mp4"  -> koi bhi video file
# "rtsp://ip:port/..."  -> CCTV / IP camera stream
VIDEO_SOURCE = os.path.join(BASE_DIR, "videos", "parking.mp4")

# ---------------- MODE ----------------
# True  -> AUTO MODE: system khud vehicles count karega, koi manual
#          slot selection nahi chahiye. Aap sirf TOTAL_PARKING_SLOTS
#          batayein, system khud Occupied/Available nikal lega.
# False -> MANUAL MODE: parking/slot_selector.py se sahi slots draw
#          karne padenge (per-slot accuracy zyada, lekin manual kaam hai)
AUTO_MODE = True

# Auto mode mein total parking capacity yahan batayein (ek dafa)
TOTAL_PARKING_SLOTS = 120 

# ---------------- SLOTS (manual mode only) ----------------
SLOTS_JSON = os.path.join(BASE_DIR, "data", "parking_slots.json")

# ---------------- DETECTION METHOD ----------------
# "opencv" -> fast, simple, pixel/threshold based (needs manual slots)
# "yolo"   -> accurate, detects actual vehicles (needed for AUTO_MODE)
DETECTION_METHOD = "yolo"
YOLO_IMAGE_SIZE = 1280
# OpenCV method settings
PIXEL_THRESHOLD = 900

# YOLO method settings
YOLO_MODEL_PATH = os.path.join(BASE_DIR, "models", "yolov8n.pt")
YOLO_CONFIDENCE = 0.25
# A slot counts as "Occupied" if a detected vehicle's box overlaps
# the slot by at least this fraction (Intersection over slot area)
YOLO_OVERLAP_THRESHOLD = 0.35

# ---------------- DATABASE ----------------
DB_PATH = os.path.join(BASE_DIR, "database", "smart_parking.db")

# ---------------- DASHBOARD ----------------
DASHBOARD_HOST = "0.0.0.0"
DASHBOARD_PORT = 5000
DASHBOARD_REFRESH_MS = 3000
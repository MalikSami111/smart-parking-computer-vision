"""
SMART PARKING SYSTEM - Main Application
=========================================
AUTO_MODE = True (config.py mein) -> koi manual slot-selection nahi
chahiye. System khud video dekh kar vehicles count karta hai aur
Total/Occupied/Available batata hai.

AUTO_MODE = False -> pehle 'python parking/slot_selector.py' chala
kar slots manually define karein, phir per-slot green/red boxes
ke sath status milega.

Usage:
    python app.py
"""

import time
import cv2

from config import config
from camera.camera import Camera
from database.db import init_db
from database import queries

COLOR_AVAILABLE = (0, 200, 0)
COLOR_OCCUPIED = (0, 0, 255)
COLOR_VEHICLE_BOX = (0, 200, 255)
COLOR_HEADER_BG = (40, 40, 40)

DB_WRITE_INTERVAL_SEC = 2


def draw_header(frame, total, occupied, available):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 70), COLOR_HEADER_BG, -1)

    cv2.putText(frame, "SMART PARKING SYSTEM", (15, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    stats = f"Total: {total}   Occupied: {occupied}   Available: {available}"
    cv2.putText(frame, stats, (15, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    status_text = "PARKING AVAILABLE" if available > 0 else "PARKING FULL"
    status_color = COLOR_AVAILABLE if available > 0 else COLOR_OCCUPIED
    text_size = cv2.getTextSize(status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
    cv2.putText(frame, status_text, (w - text_size[0] - 15, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)


def draw_vehicles(frame, vehicles):
    for (x1, y1, x2, y2, cls_name, conf) in vehicles:
        cv2.rectangle(frame, (x1, y1), (x2, y2), COLOR_VEHICLE_BOX, 2)
        cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, max(y1 - 6, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLOR_VEHICLE_BOX, 1)


def draw_slots(frame, slots, statuses):
    for slot in slots:
        x, y, w, h = slot["x"], slot["y"], slot["w"], slot["h"]
        status = statuses[slot["id"]]
        color = COLOR_AVAILABLE if status == "Available" else COLOR_OCCUPIED
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, f"{slot['id']:02d}", (x + 5, y + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)


def run_auto_mode():
    from detection.auto_counter import AutoCounter

    print(f"AUTO MODE: system khud {config.TOTAL_PARKING_SLOTS} slots ka hisaab rakhega.")
    print("Koi manual selection nahi chahiye. Press 'q' to quit.")

    counter = AutoCounter()
    cam = Camera(config.VIDEO_SOURCE)

    while True:
        ret, frame = cam.get_frame()
        if not ret:
            print("Failed to read frame. Exiting.")
            break

        summary, vehicles = counter.analyze(frame)

        draw_vehicles(frame, vehicles)
        draw_header(frame, summary["total"], summary["occupied"], summary["available"])

        cv2.imshow("Smart Parking System (Auto Mode)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()


def run_manual_mode():
    from parking.slot_manager import SlotManager

    manager = SlotManager(config.SLOTS_JSON)
    slots = manager.load()

    if not slots:
        print("No parking slots found!")
        print("Run this first:  python parking/slot_selector.py")
        print("Ya config/config.py mein AUTO_MODE = True kar dein (manual selection ki zaroorat khatam ho jayegi).")
        return

    init_db()
    queries.sync_slots(slots)

    if config.DETECTION_METHOD == "yolo":
        from detection.vehicle_detector import VehicleDetector
        detector = VehicleDetector()
        mode = "yolo"
    else:
        from detection.slot_detector import SlotDetector
        detector = SlotDetector()
        mode = "opencv"

    cam = Camera(config.VIDEO_SOURCE)
    last_status = {s["id"]: None for s in slots}
    last_db_write = 0

    print(f"MANUAL MODE: {len(slots)} slots loaded. Press 'q' to quit.")

    while True:
        ret, frame = cam.get_frame()
        if not ret:
            print("Failed to read frame. Exiting.")
            break

        if mode == "yolo":
            statuses, vehicles = detector.detect_all(frame, slots)
        else:
            statuses = detector.detect_all(frame, slots)
            vehicles = []

        total = len(slots)
        occupied = sum(1 for s in statuses.values() if s == "Occupied")
        available = total - occupied

        now = time.time()
        if now - last_db_write >= DB_WRITE_INTERVAL_SEC:
            for slot_id, status in statuses.items():
                if status != last_status[slot_id]:
                    queries.update_slot_status(slot_id, status)
                    last_status[slot_id] = status
            last_db_write = now

        draw_slots(frame, slots, statuses)
        if mode == "yolo":
            draw_vehicles(frame, vehicles)
        draw_header(frame, total, occupied, available)

        cv2.imshow("Smart Parking System (Manual Mode)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()


def main():
    if config.AUTO_MODE:
        run_auto_mode()
    else:
        run_manual_mode()


if __name__ == "__main__":
    main()
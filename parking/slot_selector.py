"""
Slot Selector Tool
===================
Run this once per camera/video to manually draw parking slot
rectangles on a snapshot. Click-drag to draw a box for each slot.

Controls:
    Left-click + drag  -> draw a new slot rectangle
    'z'                -> undo last slot
    's'                -> save slots and exit
    'q'                -> quit without saving
"""

import sys
import os
import cv2

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parking.slot_manager import SlotManager  # noqa: E402
from config import config  # noqa: E402

drawing = False
ix, iy = -1, -1
rects = []
frame_copy = None
frame_original = None


def mouse_callback(event, x, y, flags, param):
    global drawing, ix, iy, frame_copy

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        frame_copy = frame_original.copy()
        draw_all_rects(frame_copy)
        cv2.rectangle(frame_copy, (ix, iy), (x, y), (0, 255, 255), 2)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        x0, x1 = sorted([ix, x])
        y0, y1 = sorted([iy, y])
        w, h = x1 - x0, y1 - y0
        if w > 5 and h > 5:  # ignore accidental tiny clicks
            rects.append((x0, y0, w, h))
        frame_copy = frame_original.copy()
        draw_all_rects(frame_copy)


def draw_all_rects(img):
    for i, (x, y, w, h) in enumerate(rects, start=1):
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(img, str(i), (x + 5, y + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)


def select_slots(source=None, json_path=None):
    source = source if source is not None else config.VIDEO_SOURCE
    json_path = json_path or config.SLOTS_JSON
    global frame_original, frame_copy

    cap = cv2.VideoCapture(source)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        print(f"Could not read a frame from source: {source}")
        return

    frame_original = frame
    frame_copy = frame.copy()

    cv2.namedWindow("Define Parking Slots")
    cv2.setMouseCallback("Define Parking Slots", mouse_callback)

    print("Draw rectangles for each slot. Press 's' to save, 'z' to undo, 'q' to quit.")

    while True:
        cv2.imshow("Define Parking Slots", frame_copy)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('z') and rects:
            rects.pop()
            frame_copy = frame_original.copy()
            draw_all_rects(frame_copy)

        elif key == ord('s'):
            manager = SlotManager(json_path)
            manager.set_slots_from_rects(rects)
            print(f"Saved {len(rects)} slots to {json_path}")
            break

        elif key == ord('q'):
            print("Quit without saving.")
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    # Source/path are read from config/config.py by default
    select_slots()

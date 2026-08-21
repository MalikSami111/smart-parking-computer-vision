# 🅿️ Smart Parking System — Full Project

CCTV/webcam ya kisi bhi video (jaise YouTube se download ki hui parking
video) se parking slots ka occupied/available status live detect karta
hai. Do detection methods included hain (OpenCV + YOLO), SQLite database
mein history save hoti hai, aur ek live web dashboard bhi hai.

## Kya included hai

| Module | Kaam |
|---|---|
| `camera/` | Webcam, video file, ya RTSP/CCTV stream se video lena |
| `parking/` | Mouse se click-drag kar ke parking slots define karna |
| `detection/slot_detector.py` | OpenCV pixel/edge analysis (fast, simple) |
| `detection/vehicle_detector.py` | YOLOv8 vehicle detection (accurate, recommended) |
| `database/` | SQLite — current status + history save karta hai |
| `dashboard/` | Flask web dashboard — live counters, slot grid, usage chart |
| `app.py` | Sab kuch jodta hai — live OpenCV window chalata hai |

## Setup

```bash
cd smart-parking-system
pip install -r requirements.txt
```

Pehli dafa YOLO mode chalane par `ultralytics` khud `yolov8n.pt` model
(~6MB) download karega — internet chahiye hoga.

## Step 1 — YouTube se parking video download karein

Kisi bhi tool (yt-dlp, online converter, etc.) se parking lot ki video
download kar ke is naam se rakh dein:

```
smart-parking-system/videos/parking.mp4
```

> Achi video woh hai jisme camera fixed ho (drone/moving shot nahi) aur
> parking slots clearly dikhte hon, taake slot coordinates sahi rahein.

Agar webcam use karni ho to `config/config.py` mein:

```python
VIDEO_SOURCE = 0
```

## Step 2 — Detection method choose karein

`config/config.py` mein:

```python
DETECTION_METHOD = "yolo"     # accurate — real vehicles detect karta hai (recommended)
# ya
DETECTION_METHOD = "opencv"   # fast, simple pixel-based — no download needed
```

## Step 3 — Parking slots define karein (ek dafa karna hai)

```bash
python parking/slot_selector.py
```

- Har parking space par **click + drag** kar ke box banayein
- `z` — last box undo
- `s` — save kar ke exit (`data/parking_slots.json` banega)
- `q` — bina save kiye quit

## Step 4 — System chalayein

```bash
python app.py
```

- Live window mein har slot 🟢 (available) ya 🔴 (occupied) dikhega
- YOLO mode mein detected vehicles ke around amber box bhi dikhega
- `q` press kar ke band karein
- Har status-change database mein automatically save hoti hai

## Step 5 — Web Dashboard (optional, ek alag terminal mein)

```bash
python dashboard/app.py
```

Browser mein kholein: **http://localhost:5000**

Dashboard live dikhata hai:
- Total / Occupied / Available counters + occupancy rate
- Har slot ka color-coded grid
- Pichle 12 ghanton ka usage bar chart
- Recent activity log

`app.py` aur `dashboard/app.py` dono ek hi database file
(`database/smart_parking.db`) share karte hain, isliye dono ek sath
chalte reh sakte hain.

## Tuning

**YOLO mode** — `config/config.py`:
- `YOLO_CONFIDENCE` (default `0.35`) — kam karein agar vehicles miss ho rahe hon
- `YOLO_OVERLAP_THRESHOLD` (default `0.35`) — kitna % overlap ho to slot ko occupied maana jaye

**OpenCV mode** — `detection/slot_detector.py`:
- `area_ratio_threshold` (default `0.035` = 3.5%) — agar empty slots
  bhi "Occupied" dikha rahe hain to isko **badhayein**; agar occupied
  slots "Available" dikha rahe hain to **kam** karein.

## Folder Structure

```
smart-parking-system/
├── app.py                       # Main app — camera + detection + DB + live UI
├── config/config.py              # Sab settings yahan se control hoti hain
├── camera/camera.py
├── parking/
│   ├── slot_manager.py
│   └── slot_selector.py          # Interactive slot-drawing tool
├── detection/
│   ├── slot_detector.py          # OpenCV method
│   └── vehicle_detector.py       # YOLO method
├── database/
│   ├── db.py
│   └── queries.py
├── dashboard/
│   ├── app.py                    # Flask server
│   ├── templates/dashboard.html
│   └── static/{css,js}/
├── data/parking_slots.json       # slot_selector.py se generate hoti hai
├── videos/parking.mp4            # ← YOUTUBE VIDEO YAHAN RAKHEIN
└── requirements.txt
```

## Roadmap Status

1. ✅ Camera module
2. ✅ Parking slot definition
3. ✅ Occupancy detection (OpenCV)
4. ✅ Occupancy detection (YOLO)
5. ✅ Database (SQLite + history)
6. ✅ Web dashboard (Flask + Chart.js)
7. ⬜ Advanced: number plate recognition, entry/exit counting, parking duration, admin login, email/SMS alerts

Agle phase (7) ke liye jab chahein bata dein — number plate recognition
ya entry/exit counting add kar denge.

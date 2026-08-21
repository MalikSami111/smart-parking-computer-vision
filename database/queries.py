"""
Database Queries
==================
Saare INSERT/UPDATE/SELECT helper functions yahan hain, taake app.py
aur dashboard/app.py inhe seedha call kar sakein.
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_connection  # noqa: E402


def sync_slots(slots):
    """
    Ensure every slot from parking_slots.json exists in the DB.
    Called once at startup.
    """
    conn = get_connection()
    cur = conn.cursor()
    for slot in slots:
        cur.execute("""
            INSERT INTO parking_slots (slot_number, x, y, width, height, status)
            VALUES (?, ?, ?, ?, ?, 'Available')
            ON CONFLICT(slot_number) DO UPDATE SET
                x=excluded.x, y=excluded.y, width=excluded.width, height=excluded.height
        """, (slot["id"], slot["x"], slot["y"], slot["w"], slot["h"]))
    conn.commit()
    conn.close()


def update_slot_status(slot_number, status):
    """Update current status of one slot + log a history row."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE parking_slots
        SET status = ?, last_updated = CURRENT_TIMESTAMP
        WHERE slot_number = ?
    """, (status, slot_number))
    cur.execute("""
        INSERT INTO parking_history (slot_number, status)
        VALUES (?, ?)
    """, (slot_number, status))
    conn.commit()
    conn.close()


def get_current_status():
    """Returns list of dicts for every slot's current status."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT slot_number, x, y, width, height, status, last_updated FROM parking_slots ORDER BY slot_number")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_summary():
    """Returns {total, occupied, available}."""
    rows = get_current_status()
    total = len(rows)
    occupied = sum(1 for r in rows if r["status"] == "Occupied")
    return {"total": total, "occupied": occupied, "available": total - occupied}


def get_hourly_occupancy(hours_back=12):
    """
    Returns hourly occupancy counts for the last `hours_back` hours,
    used to draw the 'Parking Usage Today' chart on the dashboard.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT strftime('%Y-%m-%d %H:00', timestamp) AS hour_bucket,
               COUNT(*) AS occupied_events
        FROM parking_history
        WHERE status = 'Occupied'
          AND timestamp >= datetime('now', ?)
        GROUP BY hour_bucket
        ORDER BY hour_bucket
    """, (f'-{hours_back} hours',))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_recent_history(limit=50):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_number, status, timestamp
        FROM parking_history
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

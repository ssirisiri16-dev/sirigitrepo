import os
import time
import json
import hashlib
from pathlib import Path
from datetime import datetime
from threading import Thread

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from openpyxl import load_workbook
from plyer import notification

try:
    from google import genai
except ImportError:
    genai = None

# ---- CONFIGURATION ----
EXCEL_FILE = Path(r"C:\Users\YOUR_USER\Documents\workbook.xlsx")
POLL_SECONDS = 2
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LOG_FILE = Path(__file__).with_name("activity_log.jsonl")
STATE_FILE = Path(__file__).with_name("previous_snapshot.json")

def popup(title, message):
    try:
        notification.notify(
            title=title,
            message=message[:250],
            app_name="Excel Security Monitor",
            timeout=10
        )
    except Exception as exc:
        print("Notification error:", exc)
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {title}: {message}")

def log_event(event):
    event["timestamp"] = datetime.now().isoformat(timespec="seconds")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

def gemini_explanation(event):
    if not GEMINI_API_KEY or genai is None:
        return "Gemini analysis skipped (set GEMINI_API_KEY and install google-genai)."
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=(
                "You are an Excel security event analyst. Explain this event in "
                "one short, cautious sentence. Do not claim malicious intent. "
                f"Event: {json.dumps(event, ensure_ascii=False)}"
            )
        )
        return response.text.strip()
    except Exception as exc:
        return f"Gemini unavailable: {exc}"

def workbook_snapshot(path):
    # data_only=False preserves formulas in the snapshot
    wb = load_workbook(path, data_only=False, read_only=False)
    snap = {}
    try:
        for ws in wb.worksheets:
            cells = {}
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        cells[cell.coordinate] = str(cell.value)
            snap[ws.title] = {
                "max_row": ws.max_row,
                "max_column": ws.max_column,
                "cells": cells
            }
    finally:
        wb.close()
    return snap

def compare_snapshots(old, new):
    events = []
    old_sheets, new_sheets = set(old), set(new)
    for name in sorted(new_sheets - old_sheets):
        events.append({"action": "worksheet_added", "sheet": name})
    for name in sorted(old_sheets - new_sheets):
        events.append({"action": "worksheet_deleted", "sheet": name})

    for name in sorted(old_sheets & new_sheets):
        a, b = old[name]["cells"], new[name]["cells"]
        changed = [c for c in set(a) & set(b) if a[c] != b[c]]
        added = [c for c in set(b) - set(a)]
        removed = [c for c in set(a) - set(b)]
        for c in changed[:100]:
            events.append({
                "action": "cell_modified", "sheet": name, "cell": c,
                "old_value": a[c][:100], "new_value": b[c][:100]
            })
        if added:
            events.append({
                "action": "cells_added_or_row_inserted",
                "sheet": name, "cells": added[:30],
                "note": "Snapshot comparison cannot always distinguish row insertion from pasted cells."
            })
        if removed:
            events.append({
                "action": "cells_removed_or_row_deleted",
                "sheet": name, "cells": removed[:30],
                "note": "Snapshot comparison cannot always distinguish row deletion from cleared cells."
            })
    return events

def save_snapshot(snapshot):
    STATE_FILE.write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")

def monitor_workbook():
    if not EXCEL_FILE.exists():
        popup("Configuration needed", f"Excel file not found: {EXCEL_FILE}")
        print("Edit EXCEL_FILE near the top of monitor.py.")
        return

    try:
        previous = workbook_snapshot(EXCEL_FILE)
        save_snapshot(previous)
    except Exception as exc:
        popup("Cannot read workbook", f"Close Excel if needed, then check file permissions. {exc}")
        return

    popup("Excel monitor started", f"Monitoring {EXCEL_FILE.name}")
    last_mtime = EXCEL_FILE.stat().st_mtime

    while True:
        time.sleep(POLL_SECONDS)
        try:
            current_mtime = EXCEL_FILE.stat().st_mtime
            if current_mtime == last_mtime:
                continue
            # Wait briefly for Excel to finish writing the file.
            time.sleep(1)
            current = workbook_snapshot(EXCEL_FILE)
            events = compare_snapshots(previous, current)
            if not events:
                event = {"action": "workbook_file_changed", "file": EXCEL_FILE.name}
                events = [event]

            for event in events:
                event["file"] = EXCEL_FILE.name
                explanation = gemini_explanation(event)
                log_event({**event, "gemini_analysis": explanation})
                popup(f"Excel activity: {event['action']}", explanation)

            previous = current
            save_snapshot(previous)
            last_mtime = EXCEL_FILE.stat().st_mtime
        except PermissionError:
            # Excel may temporarily lock the file while saving; retry next cycle.
            continue
        except Exception as exc:
            popup("Monitoring warning", str(exc))
            time.sleep(3)

if __name__ == "__main__":
    monitor_workbook()

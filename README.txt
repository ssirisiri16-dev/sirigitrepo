# Excel + Gemini Desktop Monitor (Windows)

## What this starter monitors
- Changes saved to one local `.xlsx` workbook.
- Cell edits and changed cell locations.
- Added/removed cell contents, which may indicate row insertion/deletion.
- Worksheet additions/deletions.
- Windows desktop popup alerts.
- Optional Gemini explanation of each detected event.
- Local JSONL activity log.

## Important limitations
This is a **saved-file change monitor**, not a complete Microsoft 365 audit system.
- It cannot reliably detect every view/open or download.
- It cannot reliably identify which Windows user made a change.
- A local snapshot diff cannot always distinguish an inserted/deleted row from pasted or cleared cells.
- Changes that have not yet been saved by Excel are not visible to this monitor.
- For shared OneDrive/SharePoint workbooks, use Microsoft Purview Audit / Microsoft 365 audit events for view, download, and actor identity. Those capabilities depend on the tenant, licensing, retention, and administrator permissions.

## Setup
1. Install Python 3.10+ on Windows.
2. Extract this ZIP.
3. Open `monitor.py` and change `EXCEL_FILE` to the full path of your workbook, for example:
   `Path(r"C:\Users\Anu\Documents\Sales.xlsx")`
4. Open Command Prompt in this folder and run:
   `py -m venv .venv`
   `.venv\Scripts\activate`
   `pip install -r requirements.txt`
5. Optional Gemini setup:
   - Create an API key in Google AI Studio.
   - In Command Prompt, set it for this session:
     `set GEMINI_API_KEY=YOUR_API_KEY`
   - Do not paste your API key into chat or commit it to source control.
6. Run:
   `python monitor.py`

Keep the command window running. To stop, press Ctrl+C.

## Test
Make a copy of a workbook, point `EXCEL_FILE` to the copy, run the monitor, edit a cell, save, and check for a Windows notification. Review `activity_log.jsonl`.

## Run at Windows startup
After testing, create a Windows Task Scheduler task that runs:
- Program: path to `.venv\Scripts\python.exe`
- Arguments: full path to `monitor.py`
- Start in: extracted project folder

Use your own Windows account and ensure desktop notifications are enabled.

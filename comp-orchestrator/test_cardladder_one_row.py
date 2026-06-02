from __future__ import annotations

import json
import threading
import time
import urllib.request

from bridge_server import BridgeServer, BridgeState
from workbook_io import DEFAULT_SHEET, DEFAULT_WORKBOOK, read_card_rows


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


state = BridgeState()
rows = read_card_rows(DEFAULT_WORKBOOK, DEFAULT_SHEET)[:1]
state.set_rows(rows)
server = BridgeServer(state)
server.start()

try:
    command_id = state.start_all_comps()
    row = rows[0]
    print(json.dumps({
        "ok": True,
        "bridge": "http://127.0.0.1:8765",
        "commandId": command_id,
        "testRow": {
            "excelRow": row.excel_row,
            "certNumber": row.cert_number,
            "grader": row.grader,
            "cardTitle": row.card_title,
        },
        "message": "Reload/enable the Card Ladder extension, then wait for a result.",
    }, indent=2))

    deadline = time.time() + 180
    last_value = None
    while time.time() < deadline:
        snapshot = state.snapshot()
        current = snapshot["rows"][0]
        value = current.get("card_ladder_value")
        status = current.get("status")
        if value != last_value or status:
            print(json.dumps({"status": status, "cardLadderValue": value, "notes": current.get("notes")}))
            last_value = value
        if value is not None or status in {"Card Ladder review", "Card Ladder not found"}:
            break
        time.sleep(2)

    print(json.dumps({"final": state.snapshot()["rows"][0]}, indent=2))
finally:
    threading.Thread(target=server.stop, daemon=True).start()
    time.sleep(0.2)

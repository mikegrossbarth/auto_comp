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


def post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST", headers={"content-type": "application/json"})
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


state = BridgeState()
state.set_rows(read_card_rows(DEFAULT_WORKBOOK, DEFAULT_SHEET)[:2])
server = BridgeServer(state, port=8766)
server.start()

try:
    command_id = state.start_all_comps()
    command = get_json("http://127.0.0.1:8766/command")
    assert command["command"]["id"] == command_id
    row = command["command"]["queue"][0]
    post_json("http://127.0.0.1:8766/result/cardladder", {**row, "value": 123.45, "status": "ok"})
    post_json("http://127.0.0.1:8766/finish/cardladder", {"ok": True})
    snapshot = get_json("http://127.0.0.1:8766/status")
    assert snapshot["rows"][0]["card_ladder_value"] == 123.45
    assert snapshot["cardladderRunning"] is False
    print(json.dumps({"ok": True, "commandId": command_id, "firstValue": snapshot["rows"][0]["card_ladder_value"]}))
finally:
    threading.Thread(target=server.stop, daemon=True).start()
    time.sleep(0.2)

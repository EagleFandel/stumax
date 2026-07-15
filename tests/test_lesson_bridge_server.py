import json
import threading
import time
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from src.lesson_bridge_server import BridgeHandler, INBOX_DIR, is_local_origin


def make_event(event_id="e1", action="not_understood"):
    return {
        "event_id": event_id,
        "schema_version": 1,
        "lesson_id": "l1",
        "question_id": "q1",
        "step_id": "s1",
        "action": action,
        "at": "2026-07-15T12:00:00+08:00",
    }


class ServerThread:
    def __init__(self, port):
        self.server = HTTPServer(("127.0.0.1", port), BridgeHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def start(self):
        self.thread.start()
        time.sleep(0.1)

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


def test_is_local_origin():
    assert is_local_origin("null") is True
    assert is_local_origin("") is True
    assert is_local_origin("http://127.0.0.1:8123") is True
    assert is_local_origin("http://localhost:8123") is True
    assert is_local_origin("https://example.com") is False


def test_remote_origin_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr("src.lesson_bridge_server.INBOX_DIR", tmp_path)
    srv = ServerThread(18124)
    srv.start()
    try:
        req = Request("http://127.0.0.1:18124/feedback", data=b"{}", method="POST")
        req.add_header("Origin", "https://evil.com")
        req.add_header("Content-Type", "application/json")
        with pytest.raises(HTTPError) as exc:
            urlopen(req)
        assert exc.value.code == 403
    finally:
        srv.stop()


def test_feedback_writes_batch(tmp_path, monkeypatch):
    monkeypatch.setattr("src.lesson_bridge_server.INBOX_DIR", tmp_path)
    srv = ServerThread(18125)
    srv.start()
    try:
        payload = json.dumps({"events": [make_event("e2")]}, ensure_ascii=False).encode("utf-8")
        req = Request("http://127.0.0.1:18125/feedback", data=payload, method="POST")
        req.add_header("Origin", "null")
        req.add_header("Content-Type", "application/json")
        resp = urlopen(req)
        data = json.loads(resp.read().decode("utf-8"))
        assert data["accepted_event_ids"] == ["e2"]
        assert "batch_id" in data

        files = list(tmp_path.glob("*.json"))
        assert len(files) == 1
        batch = json.loads(files[0].read_text(encoding="utf-8"))
        assert batch["lesson_id"] == "l1"
        assert batch["events"][0]["event_id"] == "e2"
    finally:
        srv.stop()


def test_duplicate_event_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr("src.lesson_bridge_server.INBOX_DIR", tmp_path)
    srv = ServerThread(18126)
    srv.start()
    try:
        payload = json.dumps({"events": [make_event("e3")]}, ensure_ascii=False).encode("utf-8")
        req = Request("http://127.0.0.1:18126/feedback", data=payload, method="POST")
        req.add_header("Origin", "null")
        req.add_header("Content-Type", "application/json")
        urlopen(req)

        resp2 = urlopen(req)
        data2 = json.loads(resp2.read().decode("utf-8"))
        assert data2["accepted_event_ids"] == []

        files = list(tmp_path.glob("*.json"))
        assert len(files) == 1
    finally:
        srv.stop()

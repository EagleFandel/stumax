from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = ROOT / "data" / "inbox" / "learning-feedback"
PLAN_PATH = ROOT / "data" / "learning-plan.json"
ALLOWED_ORIGINS = {"null", "127.0.0.1", "localhost"}


def is_local_origin(origin: str) -> bool:
    if origin in ("null", ""):
        return True
    parsed = urlparse(origin)
    hostname = parsed.hostname or ""
    if hostname in ("127.0.0.1", "localhost"):
        return True
    return False


def load_existing_event_ids(inbox_dir: Path) -> set:
    ids = set()
    for path in inbox_dir.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            for event in data.get("events", []):
                ids.add(event.get("event_id"))
        except Exception:
            continue
    return ids


def validate_event(event):
    required = ["event_id", "schema_version", "lesson_id", "question_id", "step_id", "action", "at"]
    for key in required:
        if key not in event:
            raise ValueError(f"event.{key} is required")
    if event.get("schema_version") != 1:
        raise ValueError("event.schema_version must be 1")


def write_batch(inbox_dir: Path, lesson_id: str, events: list) -> tuple[str, list]:
    inbox_dir.mkdir(parents=True, exist_ok=True)
    existing_ids = load_existing_event_ids(inbox_dir)
    new_events = [e for e in events if e.get("event_id") not in existing_ids]
    if not new_events:
        batch_id = str(uuid.uuid4())
        return batch_id, []

    batch_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    safe_lesson = "".join(c if c.isalnum() or c in "-_" else "_" for c in lesson_id)
    filename = f"{timestamp}-{safe_lesson}-{batch_id}.json"
    path = inbox_dir / filename

    batch = {
        "batch_id": batch_id,
        "schema_version": 1,
        "lesson_id": lesson_id,
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "events": new_events,
        "accepted_event_ids": [e["event_id"] for e in new_events],
    }
    path.write_text(json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
    return batch_id, batch["accepted_event_ids"]


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[bridge] {self.address_string()} - {format % args}")

    def _send_json(self, status: int, body: dict):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin", "*"))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        origin = self.headers.get("Origin", "")
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", origin if origin else "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _require_local_origin(self):
        origin = self.headers.get("Origin", "")
        if not is_local_origin(origin):
            self._send_json(403, {"error": "remote origin not allowed"})
            return False
        return True

    def do_GET(self):
        if not self._require_local_origin():
            return

        parsed = urlparse(self.path)
        if parsed.path != "/plan":
            self._send_json(404, {"error": "not found"})
            return

        try:
            if PLAN_PATH.exists():
                plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
            else:
                plan = {"schema_version": 1, "tasks": []}
        except Exception as exc:
            self._send_json(500, {"error": f"failed to load plan: {exc}"})
            return

        self._send_json(200, plan)

    def do_POST(self):
        if not self._require_local_origin():
            return

        parsed = urlparse(self.path)
        if parsed.path != "/feedback":
            self._send_json(404, {"error": "not found"})
            return

        content_type = self.headers.get("Content-Type", "")
        if "application/json" not in content_type:
            self._send_json(400, {"error": "Content-Type must be application/json"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            payload = json.loads(body.decode("utf-8"))
        except Exception as exc:
            self._send_json(400, {"error": f"invalid json: {exc}"})
            return

        events = payload.get("events", [])
        if not isinstance(events, list) or not events:
            self._send_json(400, {"error": "events must be a non-empty list"})
            return

        try:
            for event in events:
                validate_event(event)
            lesson_ids = {e.get("lesson_id") for e in events}
            if len(lesson_ids) > 1:
                raise ValueError("all events must share the same lesson_id")
            lesson_id = lesson_ids.pop()
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return

        batch_id, accepted_ids = write_batch(INBOX_DIR, lesson_id, events)
        self._send_json(200, {"batch_id": batch_id, "accepted_event_ids": accepted_ids})


def run_server(port: int = 8124):
    server = HTTPServer(("127.0.0.1", port), BridgeHandler)
    print(f"Lesson bridge server listening on http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down bridge server.")
    finally:
        server.server_close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8124)
    args = parser.parse_args()
    run_server(args.port)


if __name__ == "__main__":
    main()

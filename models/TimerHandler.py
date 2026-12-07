# SPDX-FileCopyrightText: 2026 Šimon Raichl
# SPDX-License-Identifier: MIT

from http.server import BaseHTTPRequestHandler
import json

from pathlib import Path
from models.TimerState import TimerState

OVERLAY_HTML = (
    Path(__file__).resolve().parent / ".." / "overlay" / "overlay.html"
).read_text(encoding="utf-8")

class TimerHandler(BaseHTTPRequestHandler):
    def __init__(self, state: TimerState, *args, **kwargs):
        self.state = state
        super().__init__(*args, **kwargs)

    def do_GET(self):
        match self.path:
            case "/":
                self.get_overlay_html()
            case "/current-time":
                self.get_current_time()
            case _:
                self.send_response(404)
                self.end_headers()  

    def get_overlay_html(self) -> None:
        body = OVERLAY_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def get_current_time(self) -> None:
        payload = json.dumps({
            "text": self.state.get_display_text()
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        return

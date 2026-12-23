"""What the sidebar page shows: connection, recent scans and the last log lines."""
from __future__ import annotations

import json
import threading
import time
from collections import deque
from pathlib import Path


class State:
    def __init__(self, data: Path) -> None:
        self.file = data / "history.json"
        self.lock = threading.Lock()
        self.scanner = "starting"  # starting, searching, ready, scanning, away
        self.address = ""
        self.test_mode = False
        self.language = "auto"
        self.processing = ""  # name of the scan in OCR, and when it began
        self.processing_since = 0.0
        self.lines: deque[str] = deque(maxlen=60)
        try:
            self.scans = json.loads(self.file.read_text(encoding="utf-8"))[-20:]
        except (OSError, ValueError):
            self.scans = []

    def log(self, line: str) -> None:
        with self.lock:
            self.lines.append(line)

    def start_processing(self, name: str) -> None:
        self.processing, self.processing_since = name, time.monotonic()

    def stop_processing(self) -> None:
        self.processing = ""

    def _save(self) -> None:
        self.file.write_text(json.dumps(self.scans, ensure_ascii=False), encoding="utf-8")

    def add_scan(self, name: str, pages: int, skipped: int, searchable: bool) -> None:
        with self.lock:
            self.scans = [s for s in self.scans if s["name"] != name][-19:]
            self.scans.append({"name": name, "time": int(time.time()), "pages": pages,
                               "skipped": skipped, "searchable": searchable, "saved": False})
            self._save()

    def mark_saved(self, name: str) -> None:
        with self.lock:
            for scan in self.scans:
                if scan["name"] == name:
                    scan["saved"] = True
            self._save()

    def snapshot(self) -> dict:
        with self.lock:
            return {"scanner": self.scanner, "address": self.address,
                    "test_mode": self.test_mode, "language": self.language,
                    "processing": self.processing,
                    "processing_seconds": int(time.monotonic() - self.processing_since),
                    "scans": self.scans[::-1], "log": list(self.lines)}

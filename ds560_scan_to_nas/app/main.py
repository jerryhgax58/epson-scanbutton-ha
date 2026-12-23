"""Home Assistant app: starts the scan daemon and the PDF worker."""
from __future__ import annotations

import json
import logging
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

from i18n import level, set_language, t, translate
from worker import Worker, check_target

DATA = Path(os.environ.get("DATA_DIR", "/data"))
API = "http://supervisor/core/api"
log = logging.getLogger("main")

# Tesseract codes. Each needs its package in the Dockerfile.
LANGUAGES = {
    "English": "eng", "繁體中文": "chi_tra", "简体中文": "chi_sim", "日本語": "jpn",
    "한국어": "kor", "Deutsch": "deu", "Français": "fra", "Español": "spa",
    "Italiano": "ita", "Português": "por", "Nederlands": "nld"}
COLORS = {"color": "color", "gray": "gray", "black_white": "mono"}


def ocr_codes(names: list[str]) -> str:
    """Tesseract language string. English goes last: other scripts read better first."""
    codes = sorted({LANGUAGES[n] for n in names}, key=lambda c: (c == "eng", c))
    return "+".join(codes) or "eng"


def daemon_toml(opt: dict, inbox: Path) -> str:
    q = json.dumps  # valid TOML strings for these values
    return "\n".join([
        "[scanner]", f"host = {q(opt['scanner_host'].strip())}", 'device_id = "ES00FA"',
        "[session]", "[scan]", f"output_dir = {q(str(inbox))}",
        f"resolution = {int(opt['resolution'])}", f"color = {q(COLORS[opt['scan_color']])}",
        f"duplex = {q(bool(opt['duplex']))}",
        f"double_feed = {1 if opt['detect_stuck_pages'] else 0}", ""])


def call_api(path: str, data: dict | None = None) -> bytes:
    req = urllib.request.Request(
        f"{API}/{path}", data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        return res.read()


def ha_language() -> str:
    try:
        return json.loads(call_api("config")).get("language") or ""
    except (OSError, KeyError, ValueError):
        return ""


def make_notify(opt: dict):
    service = opt.get("notify_service")
    path = f"services/notify/{service}" if service else "services/persistent_notification/create"

    def notify(title: str, message: str) -> None:
        try:
            call_api(path, {"title": title, "message": message})
        except (OSError, KeyError) as exc:
            log.warning(t("notify_failed", exc))
    return notify


class Formatter(logging.Formatter):
    """Same look as the translated daemon lines."""

    def format(self, record: logging.LogRecord) -> str:
        text = f"{self.formatTime(record, '%Y-%m-%d %H:%M:%S')} " \
               f"{level(record.levelname)}{record.getMessage()}"
        if record.exc_info:
            text += "\n" + self.formatException(record.exc_info)
        return text


def main() -> int:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(Formatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    opt = json.loads((DATA / "options.json").read_text(encoding="utf-8"))
    choice = opt["log_language"]
    set_language(choice, ha_language() if choice == "auto" else "")
    opt["ocr_language"] = ocr_codes(opt["ocr_languages"])
    notify = make_notify(opt)
    worker = Worker(DATA, opt, notify)
    config = DATA / "daemon.toml"
    config.write_text(daemon_toml(opt, worker.inbox), encoding="utf-8")

    if opt["test_mode"]:
        log.info(t("test_mode"))
    try:
        check_target(worker.target)
        log.info(t("target_ok", worker.target))
    except OSError as exc:
        log.warning(t("target_bad", exc))
    threading.Thread(target=worker.run, daemon=True).start()

    child: subprocess.Popen | None = None

    def stop(*_):
        if child and child.poll() is None:
            child.terminate()  # lets the daemon release the scanner
            try:
                child.wait(8)
            except subprocess.TimeoutExpired:
                child.kill()
        os._exit(0)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    cmd = [sys.executable, "-m", "ds560.daemon", "--config", str(config)]
    if opt["test_mode"]:
        cmd.append("--buttons-only")
    while True:
        child = subprocess.Popen(cmd, cwd=Path(__file__).parent, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors="replace")
        for line in child.stdout:
            text, cancelled = translate(line.rstrip())
            if text is not None:
                print(text, flush=True)
            if cancelled:
                notify(t("cancel_title"), t("cancel_body", cancelled))
        log.error(t("daemon_stopped", child.wait()))
        time.sleep(10)


if __name__ == "__main__":
    sys.exit(main())

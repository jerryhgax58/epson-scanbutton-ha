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

from finder import AUTO, find_scanners, home_networks, is_scanner
from i18n import level, set_language, t, translate
from state import State
from web import serve
from worker import Worker, check_target

DATA = Path(os.environ.get("DATA_DIR", "/data"))
SUPERVISOR = "http://supervisor"
API = f"{SUPERVISOR}/core/api"
RESCAN = 120  # seconds between searches while the scanner is away
log = logging.getLogger("main")

# Tesseract codes. Each needs its package in the Dockerfile.
LANGUAGES = {
    "English": "eng", "繁體中文": "chi_tra", "简体中文": "chi_sim", "日本語": "jpn",
    "한국어": "kor", "Deutsch": "deu", "Français": "fra", "Español": "spa",
    "Italiano": "ita", "Português": "por", "Nederlands": "nld"}
COLORS = {"color": "color", "gray": "gray", "black_white": "mono"}


def ocr_codes(names: list[str]) -> str:
    """Tesseract language string. English goes last: other scripts read better first."""
    order = list(LANGUAGES.values())
    codes = sorted({LANGUAGES[n] for n in names}, key=lambda c: (c == "eng", order.index(c)))
    return "+".join(codes) or "eng"


def quality(choice: str) -> tuple[int, int]:
    """(resolution of the PDF, resolution to scan at). The scanner only knows 300 and 600."""
    dpi = int(choice.split()[0])
    return dpi, 300 if dpi <= 300 else 600


def daemon_toml(opt: dict, inbox: Path) -> str:
    q = json.dumps  # valid TOML strings for these values
    return "\n".join([
        "[scanner]", f"host = {q(opt['scanner_host'].strip())}", 'device_id = "ES00FA"',
        "[session]", "[scan]", f"output_dir = {q(str(inbox))}",
        f"resolution = {opt['scan_dpi']}", f"color = {q(COLORS[opt['scan_color']])}",
        f"duplex = {q(bool(opt['duplex']))}",
        f"double_feed = {1 if opt['detect_stuck_pages'] else 0}", ""])


def call_api(path: str, data: dict | None = None, base: str = API) -> bytes:
    req = urllib.request.Request(
        f"{base}/{path}", data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        return res.read()


def ha_language() -> str:
    try:
        return json.loads(call_api("config")).get("language") or ""
    except (OSError, KeyError, ValueError):
        return ""


def search_all() -> list[str]:
    """EPSON scanners on the networks of the Home Assistant machine."""
    try:
        info = json.loads(call_api("network/info", base=SUPERVISOR))["data"]
    except (OSError, KeyError, ValueError):
        info = {}
    networks = home_networks(info)
    log.info(t("searching", ", ".join(networks) or "?"))
    return find_scanners(networks)


def search_scanner() -> str | None:
    found = search_all()
    if len(found) > 1:
        log.warning(t("many_scanners", ", ".join(found)))
    return found[0] if found else None


def locate_scanner() -> str:
    """Last known address if it still answers, otherwise search until found."""
    memory = DATA / "scanner_address"
    known = memory.read_text().strip() if memory.exists() else ""
    if known and is_scanner(known):
        return known
    while True:
        host = search_scanner()
        if host:
            memory.write_text(host)
            log.info(t("found", host))
            return host
        log.warning(t("none_found"))
        time.sleep(60)


def make_notify(opt: dict):
    service = opt.get("notify_service")
    path = f"services/notify/{service}" if service not in (None, "", "off") else "services/persistent_notification/create"

    def notify(title: str, message: str) -> None:
        try:
            call_api(path, {"title": title, "message": message})
        except (OSError, KeyError) as exc:
            log.warning(t("notify_failed", exc))
    return notify


class HomeAssistant:
    """What the sidebar page needs from Home Assistant."""
    search = staticmethod(search_all)

    @staticmethod
    def options() -> dict:
        return json.loads((DATA / "options.json").read_text(encoding="utf-8"))

    @staticmethod
    def phones() -> list[str]:
        try:
            domains = json.loads(call_api("services"))
            names = next(d["services"] for d in domains if d["domain"] == "notify")
            return sorted(n for n in names if n.startswith("mobile_app_"))
        except (OSError, KeyError, ValueError, StopIteration):
            return []

    @staticmethod
    def save(options: dict) -> None:
        call_api("addons/self/options", {"options": options}, base=SUPERVISOR)

    @staticmethod
    def restart() -> None:
        try:
            call_api("addons/self/restart", {}, base=SUPERVISOR)
        except (OSError, KeyError) as exc:
            log.error(t("restart_failed", exc))


class PageLog(logging.Handler):
    """Copies log lines to the sidebar page."""

    def __init__(self, state: State) -> None:
        super().__init__()
        self.state = state

    def emit(self, record: logging.LogRecord) -> None:
        self.state.log(self.format(record).split("\n")[0])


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
    state = State(DATA)
    page_log = PageLog(state)
    page_log.setFormatter(Formatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler, page_log])
    opt = json.loads((DATA / "options.json").read_text(encoding="utf-8"))
    state.test_mode = opt["test_mode"]
    state.language = opt["log_language"]
    choice = opt["log_language"]
    set_language(choice, ha_language() if choice == "auto" else "")
    opt["ocr_language"] = ocr_codes(opt["ocr_languages"] + opt["more_ocr_languages"])
    opt["dpi"], opt["scan_dpi"] = quality(opt["scan_quality"])
    notify = make_notify(opt)
    worker = Worker(DATA, opt, notify, state)
    config = DATA / "daemon.toml"

    if opt["test_mode"]:
        log.info(t("test_mode"))
    try:
        target = worker.target
        check_target(target)
        log.info(t("target_ok", target))
    except OSError as exc:
        log.warning(t("target_bad", exc))
    threading.Thread(target=worker.run, daemon=True).start()
    try:
        serve(state, HomeAssistant)
    except OSError as exc:  # scanning works without the page
        log.error(t("page_failed", exc))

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

    auto = opt["scanner_host"].strip().lower() in AUTO
    if auto:
        state.scanner = "searching"
        opt["scanner_host"] = locate_scanner()
    state.scanner, state.address = "starting", opt["scanner_host"]
    config.write_text(daemon_toml(opt, worker.inbox), encoding="utf-8")
    away = threading.Event()

    def follow() -> None:
        """While the scanner is away, see whether it came back with another address."""
        while True:
            away.wait()
            time.sleep(RESCAN)
            if not away.is_set():
                continue
            host = search_scanner()
            if host and host != opt["scanner_host"]:
                log.info(t("moved", host))
                opt["scanner_host"] = state.address = host
                (DATA / "scanner_address").write_text(host)
                config.write_text(daemon_toml(opt, worker.inbox), encoding="utf-8")
                away.clear()
                if child and child.poll() is None:
                    child.terminate()
    if auto:
        threading.Thread(target=follow, daemon=True).start()

    cmd = [sys.executable, "-m", "ds560.daemon", "--config", str(config)]
    if opt["test_mode"]:
        cmd.append("--buttons-only")
    while True:
        child = subprocess.Popen(cmd, cwd=Path(__file__).parent, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors="replace")
        for line in child.stdout:
            if "Scanner nicht erreichbar" in line:
                away.set()
                state.scanner = "away"
            elif "Sitzung offen" in line:
                away.clear()
                state.scanner = "ready"
            elif "Scan-Knopf gedrückt" in line and not opt["test_mode"]:
                state.scanner = "scanning"
            elif any(w in line for w in ("Scan fertig", "Scan abgebrochen", "Scan ohne Seiten")):
                state.scanner = "ready"
            text, cancelled = translate(line.rstrip())
            if text is not None:
                print(text, flush=True)
                state.log(text)
            if cancelled:
                notify(t("cancel_title"), t("cancel_body", cancelled))
        log.error(t("daemon_stopped", child.wait()))
        time.sleep(10)


if __name__ == "__main__":
    sys.exit(main())

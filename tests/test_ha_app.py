"""Tests for settings, texts, PDF processing and delivery. No scanner needed."""
import json
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import urllib.error
import urllib.request
import tomllib
from pathlib import Path

import pikepdf
import pytest
import yaml
from PIL import Image, ImageDraw, ImageFont

APP = Path(__file__).parent.parent / "ds560_scan_to_nas"
sys.path.insert(0, str(APP / "app"))
import finder  # noqa: E402
import i18n  # noqa: E402
import main  # noqa: E402
import settings  # noqa: E402
import state as page_state  # noqa: E402
import web  # noqa: E402
import worker  # noqa: E402

CONFIG = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
LOG = "2026-01-02 10:00:00,123 INFO ds560.x: "
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def page(text="", angle=0):
    im = Image.new("RGB", (2550, 3300), (246, 244, 238))
    draw = ImageDraw.Draw(im)
    for i, line in enumerate(text.splitlines()):
        draw.text((250, 300 + i * 120), line, font=ImageFont.truetype(FONT, 50), fill=(40, 40, 45))
    return im.rotate(angle, fillcolor=(246, 244, 238), resample=Image.BICUBIC)


def pdf(path, *pages):
    pages[0].save(path, "PDF", save_all=True, append_images=pages[1:], resolution=300)


@pytest.fixture
def setup(tmp_path):
    opt = {**CONFIG["options"], "output_dir": str(tmp_path / "nas"), "ocr_language": "eng"}
    sent = []
    i18n.set_language("English")
    opt["dpi"], opt["scan_dpi"] = main.quality(opt["scan_quality"])
    return worker.Worker(tmp_path / "data", opt, lambda *a: sent.append(a)), tmp_path / "nas", sent


def test_every_setting_is_translated():
    for lang in ("en", "zh-Hant"):
        names = yaml.safe_load((APP / f"translations/{lang}.yaml").read_text(encoding="utf-8"))
        assert set(names["configuration"]) == set(CONFIG["schema"])


def test_choices_match_the_code():
    def choices(schema):
        return set(re.fullmatch(r"list\((.*)\)", schema)[1].split("|"))
    more = CONFIG["schema"]["more_ocr_languages"][0].rstrip("?")
    assert choices(CONFIG["schema"]["ocr_languages"][0]) | choices(more) == set(main.LANGUAGES)
    assert CONFIG["options"]["scan_quality"] in choices(CONFIG["schema"]["scan_quality"])
    assert sorted(map(main.quality, choices(CONFIG["schema"]["scan_quality"]))) == [
        (200, 300), (300, 300), (400, 600), (600, 600)]
    assert choices(CONFIG["schema"]["scan_color"]) == set(main.COLORS)


def test_daemon_settings():
    opt = {**CONFIG["options"], "scanner_host": " 192.0.2.5 ", "scan_dpi": 600}
    toml = tomllib.loads(main.daemon_toml(opt, Path("/data/inbox")))
    assert toml["scanner"]["host"] == "192.0.2.5"
    assert toml["scan"]["double_feed"] == 1 and toml["scan"]["resolution"] == 600
    assert main.ocr_codes(["English", "繁體中文"]) == "chi_tra+eng"
    assert main.ocr_codes(CONFIG["options"]["ocr_languages"]) == "chi_tra+chi_sim+eng"


@pytest.mark.parametrize("lang", ["English", "繁體中文"])
def test_log_texts(lang):
    i18n.set_language(lang)
    pressed, _ = i18n.translate(LOG + "Scan-Knopf gedrückt")
    assert pressed.startswith("2026-01-02 10:00:00 ▶")
    text, reason = i18n.translate(LOG + "Scan abgebrochen: Scanner meldet Fehler: ADF PJ")
    assert "ADF PJ" in reason and reason in text and "Fehler" not in text
    assert i18n.translate(LOG + "TRDT bestätigt nach 5.7 s") == (None, None)
    assert i18n.translate('  File "x.py", line 1') == (None, None)
    assert "Lock" not in i18n.translate("x.ProtocolError: Lock abgelehnt — belegt?")[0]


def test_auto_language():
    i18n.set_language("auto", "zh-Hant")
    assert i18n.t("cause", "x") == "原因：x"
    i18n.set_language("auto", "de")
    assert i18n.t("cause", "x") == "Cause: x"


def test_ocr_and_blank_pages_then_nas_returns(setup):
    w, nas, _ = setup
    text = "Invoice number 48213\nTotal amount payable 3,482.50\nPlease pay before October"
    pdf(w.inbox / "scan_1.pdf", page(text, 1.2), page(), page("Signed by the tenant"))
    w.step()
    assert not nas.exists() and (w.outbox / "scan_1.pdf").exists()  # NAS off: keep, do not create
    nas.mkdir()
    w.step()
    out = nas / "scan_1.pdf"
    with pikepdf.open(out) as result:
        assert len(result.pages) == 2
    found = subprocess.run(["pdftotext", str(out), "-"], capture_output=True, text=True).stdout
    assert "48213" in found and "tenant" in found
    assert not list(w.outbox.iterdir()) and (w.originals / "scan_1.pdf").exists()


def test_never_loses_a_scan(setup):
    w, nas, sent = setup
    nas.mkdir()
    pdf(w.inbox / "scan_1.pdf", page())            # only blank pages
    (w.inbox / "scan_2.pdf").write_bytes(b"bad")   # damaged
    w.step()
    assert (nas / "scan_1.pdf").exists() and (nas / "scan_2.pdf").read_bytes() == b"bad"
    assert len(sent) == 1


def test_no_overwrite_and_no_duplicates(setup):
    w, nas, _ = setup
    nas.mkdir()
    (nas / "scan_1.pdf").write_bytes(b"old")
    (w.outbox / "scan_1.pdf").write_bytes(b"new")
    w.deliver_all()
    assert (nas / "scan_1.pdf").read_bytes() == b"old"
    assert (nas / "scan_1_2.pdf").read_bytes() == b"new"
    shutil.copy(nas / "scan_1.pdf", w.outbox / "scan_1.pdf")
    w.deliver_all()
    assert len(list(nas.iterdir())) == 2 and not list(w.outbox.iterdir())


def test_unmounted_nas_is_refused(tmp_path):
    (tmp_path / "nas").mkdir()
    with pytest.raises(OSError):
        worker.check_target(tmp_path / "nas", tmp_path)


def test_main_starts_and_stops(tmp_path):
    """Runs main.py with a stand-in for the scan daemon."""
    for name in ("main.py", "worker.py", "i18n.py", "finder.py", "state.py", "web.py", "page.html",
                 "settings.py", "fields.json", "fast_ocr.py"):
        shutil.copy(APP / "app" / name, tmp_path)
    (tmp_path / "ds560").mkdir()
    (tmp_path / "ds560/__init__.py").touch()
    (tmp_path / "ds560/daemon.py").write_text(
        "import signal, sys, time, pathlib\n"
        "signal.signal(15, lambda *_: (pathlib.Path('stopped').touch(), sys.exit()))\n"
        "print('2026-01-02 10:00:00,123 INFO x: Scan-Knopf gedrückt', flush=True)\n"
        "time.sleep(60)\n")
    data = tmp_path / "data"
    data.mkdir()
    opt = {**CONFIG["options"], "scanner_host": "192.0.2.5", "output_dir": str(tmp_path),
           "log_language": "English"}
    (data / "options.json").write_text(json.dumps(opt))
    proc = subprocess.Popen([sys.executable, str(tmp_path / "main.py")], text=True,
                            stdout=subprocess.PIPE, env={"DATA_DIR": str(data), "PATH": "/usr/bin:/bin",
                                                         "PYTHONUTF8": "1"})
    for line in proc.stdout:
        if "Button pressed" in line:
            break
    proc.terminate()
    assert proc.wait(12) == 0
    assert (tmp_path / "stopped").exists()


def test_app_page_has_instructions():
    """Home Assistant shows README.md on the Info tab and DOCS.md on the Documentation tab."""
    readme = (APP / "README.md").read_text(encoding="utf-8")
    assert "### Set up the app" in readme and "## 設定 App" in readme
    assert readme.index("AP mode") < readme.index("## 設定 App")
    assert (APP / "DOCS.md").read_text(encoding="utf-8") == readme


def test_settings_show_both_languages():
    files = [(APP / f"translations/{lang}.yaml").read_text(encoding="utf-8") for lang in ("en", "zh-Hant")]
    assert files[0] == files[1]
    for text in yaml.safe_load(files[0])["configuration"].values():
        for part in (text["name"], text["description"]):
            assert re.search("[一-龥]", part) and re.search("[A-Za-z]{3}", part)


def test_lower_resolution_keeps_text(setup):
    w, nas, _ = setup
    nas.mkdir()
    sizes = {}
    for dpi in (300, 200):
        w.opt["dpi"] = dpi
        pdf(w.inbox / f"scan_{dpi}.pdf", page("Invoice number 48213"))
        w.step()
        out = nas / f"scan_{dpi}.pdf"
        with pikepdf.open(out) as result:
            (image,) = result.pages[0].images.values()
            sizes[dpi] = (int(image.Width), [round(float(v)) for v in result.pages[0].MediaBox])
        assert "48213" in subprocess.run(["pdftotext", str(out), "-"], capture_output=True, text=True).stdout
        pixels = subprocess.run(["pdftoppm", "-r", "50", "-gray", str(out)], capture_output=True).stdout
        assert min(pixels[20:]) < 200  # the page picture is still visible
    assert abs(sizes[200][0] - sizes[300][0] * 2 / 3) <= 1
    assert sizes[200][1] == sizes[300][1]


@pytest.mark.parametrize("turn", [0, 2, 90, 180])
def test_fast_ocr(tmp_path, turn):
    """The text must be found, and lie at the same place on the straightened page."""
    pytest.importorskip("rapidocr")  # part of the app image
    text = "\n".join(f"Invoice number {4711 + i} is payable before the end of October" for i in range(12))
    pdf(tmp_path / "in.pdf", page(text).rotate(turn, expand=turn == 90, fillcolor="white"))
    opt = {"ocr_language": "chi_tra+eng", "deskew": True, "rotate_pages": True}
    assert worker.fast_ocr(tmp_path / "in.pdf", tmp_path / "out.pdf", opt)
    out = subprocess.run(["pdftotext", "-bbox", tmp_path / "out.pdf", "-"],
                         capture_output=True, text=True, check=True).stdout
    boxes = re.findall(r'xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="[-\d.]+" yMax="[-\d.]+">([^<]+)', out)
    left, top, _ = next(b for b in boxes if b[2] == "4711")
    first = next(b for b in boxes if b[2] == "Invoice")
    assert len([b for b in boxes if b[2] == "payable"]) == 12
    assert abs(float(top) - float(first[1])) < 3  # one straight line
    if turn != 2:
        assert abs(float(first[0]) - 60) < 6 and abs(float(top) - 72) < 12  # where it was printed


def test_korean_uses_tesseract(tmp_path):
    assert not worker.fast_ocr(tmp_path / "a", tmp_path / "b", {"ocr_language": "kor+eng"})


def test_finds_scanner():
    class Scanner(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.sendall(b"IS\x80\x00\x30\x0c\x00\x00\x00\x05\x00\x00\x01\x02\x00\x00\x00")

    class Other(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.sendall(b"SSH-2.0-x")
    for handler, expected in ((Scanner, ["127.0.0.1"]), (Other, [])):
        with socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            assert finder.find_scanners(["127.0.0.0/30"], server.server_address[1]) == expected
            server.shutdown()
    info = {"interfaces": [{"enabled": True, "ipv4": {"address": ["192.0.2.7/24"]}},
                           {"enabled": True, "ipv4": {"address": ["10.1.2.3/8"]}},
                           {"enabled": False, "ipv4": {"address": ["198.51.100.1/24"]}},
                           {"enabled": True, "ipv4": None}]}
    assert finder.home_networks(info) == ["192.0.2.0/24", "10.1.2.0/24"]


def test_storage_choice(setup, monkeypatch):
    w, _, _ = setup
    assert finder.storage_path("scans") == Path("/share/scans")
    assert finder.storage_path("/share/a/b") == Path("/share/a/b")
    w.opt["output_dir"] = "auto"
    monkeypatch.setattr(worker, "find_storage", lambda: [Path("/share/one")])
    assert w.target == Path("/share/one")
    for found in ([], [Path("/share/one"), Path("/share/two")]):
        monkeypatch.setattr(worker, "find_storage", lambda found=found: found)
        with pytest.raises(OSError):
            w.target


def call(server, path, body=None, kind="application/json"):
    req = urllib.request.Request(f"http://127.0.0.1:{server.server_address[1]}{path}", data=body,
                                 headers={"Content-Type": kind})
    try:
        with urllib.request.urlopen(req, timeout=5) as res:
            return res.status, res.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""


def test_page_offers_every_setting():
    """The sidebar page and the Configuration tab must have the same settings and choices."""
    assert [f["key"] for f in settings.FIELDS if f["key"] not in CONFIG["schema"]] == []
    assert len(settings.FIELDS) == len(CONFIG["schema"])
    for field in settings.FIELDS:
        rule = CONFIG["schema"][field["key"]]
        rule = rule[0].rstrip("?") if isinstance(rule, list) else rule
        if field["kind"] in ("choice", "multi"):
            assert [c["value"] for c in field["choices"]] == rule[5:-1].split("|")
        elif field["kind"] == "number":
            assert rule.endswith(f"({field['min']},{field['max']})")
        elif field["kind"] == "bool":
            assert rule == "bool"
    assert settings.problems(CONFIG["options"], CONFIG["options"], []) == []


def test_sidebar_page(tmp_path, monkeypatch):
    monkeypatch.setattr(web, "find_storage", lambda: [Path("/share/scans")])
    state = page_state.State(tmp_path)
    state.add_scan("scan_1.pdf", 2, 1, True)
    state.mark_saved("scan_1.pdf")
    state.start_processing("scan_2.pdf")
    assert state.snapshot()["processing"] == "scan_2.pdf"
    state.stop_processing()
    assert state.snapshot()["processing"] == ""
    assert page_state.State(tmp_path).scans[0]["saved"]  # survives a restart

    class Fake:
        saved, restarted = [], threading.Event()
        search = staticmethod(lambda: ["192.0.2.5"])
        options = staticmethod(lambda: CONFIG["options"])
        phones = staticmethod(lambda: ["mobile_app_x"])
        save = saved.append
        restart = restarted.set
    server = web.serve(state, Fake, port=0, allowed="127.0.0.1")
    assert b"<main>" in call(server, "/")[1]
    assert json.loads(call(server, "/api/status")[1])["scans"][0]["pages"] == 2
    page = json.loads(call(server, "/api/settings")[1])
    assert page["storages"] == ["scans"] and page["phones"] == ["mobile_app_x"]
    assert json.loads(call(server, "/api/search", b"{}")[1]) == {"found": ["192.0.2.5"]}
    good = {"scanner_host": "192.0.2.5", "output_dir": "scans", "duplex": False,
            "keep_originals_days": 90, "ocr_languages": ["English"], "notify_service": "mobile_app_x"}
    assert call(server, "/api/settings", json.dumps(good).encode(), "text/plain")[0] == 415
    for bad in ({}, {"scanner_host": "x; rm"}, {"output_dir": "/etc"}, {"duplex": "yes"},
                {"keep_originals_days": 0}, {"keep_originals_days": 1.5}, {"blank_threshold": True},
                {"scan_color": "blue"}, {"ocr_languages": ["Klingon"]}, {"ocr_languages": []},
                {"notify_service": "a/b"}, {"unknown": 1}):
        assert call(server, "/api/settings", json.dumps(bad).encode())[0] == 400, bad
    assert call(server, "/api/settings", b"[1]")[0] == 400
    assert not Fake.saved
    assert call(server, "/api/settings", json.dumps(good).encode())[0] == 200
    assert Fake.saved == [{**CONFIG["options"], **good}] and Fake.restarted.wait(5)
    server.shutdown()
    stranger = web.serve(state, Fake, port=0)
    assert call(stranger, "/api/status")[0] == 403
    stranger.shutdown()

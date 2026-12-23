"""Turn raw scans into searchable PDFs and deliver them.

inbox/     raw PDFs written by the scan daemon
outbox/    finished PDFs waiting for the NAS
originals/ untouched raw PDFs, kept for some days

A file leaves a stage only after the next one has it, so a restart or a NAS
outage never loses a scan.
"""
from __future__ import annotations

import filecmp
import io
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pikepdf
from PIL import Image

from fast_ocr import LANGUAGES as FAST_LANGUAGES
from finder import find_storage, storage_path
from i18n import t

log = logging.getLogger("worker")
Image.MAX_IMAGE_PIXELS = None
LATE_AFTER = 600  # seconds before a waiting PDF triggers a notification


def dark_percent(page: pikepdf.Page) -> float:
    """Share of clearly dark pixels, ignoring a 3 % border. 100 if unknown."""
    images = list(page.images.values())
    if len(images) != 1:
        return 100.0
    im = pikepdf.PdfImage(images[0]).as_pil_image().convert("L")
    w, h = im.size
    im = im.crop((int(w * .03), int(h * .03), int(w * .97), int(h * .97)))
    im = im.reduce(2)  # averages out sensor noise
    hist = im.histogram()
    total, seen, paper = sum(hist), 0, 255
    for value, count in enumerate(hist):  # median = paper tone
        seen += count
        if seen * 2 >= total:
            paper = value
            break
    return 100.0 * sum(hist[: max(0, paper - 40)]) / total


def drop_blank_pages(src: Path, dst: Path, limit: float) -> tuple[int, int]:
    """Copy src to dst without blank pages. Returns (kept, removed)."""
    with pikepdf.open(src) as pdf:
        values = [dark_percent(p) for p in pdf.pages]
        blank = [i for i, v in enumerate(values) if v < limit]
        log.info(t("dark", ", ".join(f"{v:.2f}%" for v in values)))
        if not blank or len(blank) == len(values):  # never remove every page
            shutil.copyfile(src, dst)
            return len(values), 0
        for i in reversed(blank):
            del pdf.pages[i]
        pdf.save(dst)
        return len(values) - len(blank), len(blank)


def shrink_images(path: Path, dpi: int, scanned_dpi: int) -> None:
    """Lower the resolution of the page images. Runs after OCR, so OCR sees every detail."""
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        for page in pdf.pages:
            for name, raw in list(page.images.items()):
                im = pikepdf.PdfImage(raw).as_pil_image()
                size = [round(n * dpi / scanned_dpi) for n in im.size]
                im = im.convert("RGB" if im.mode not in ("L", "1") else "L")
                buf = io.BytesIO()
                im.resize(size, Image.LANCZOS).save(buf, "JPEG", quality=85, dpi=(dpi, dpi))
                new = pikepdf.Stream(pdf, buf.getvalue())
                new.Type, new.Subtype = pikepdf.Name.XObject, pikepdf.Name.Image
                new.Width, new.Height = size
                new.BitsPerComponent = 8
                new.ColorSpace = (pikepdf.Name.DeviceGray if im.mode == "L"
                                  else pikepdf.Name.DeviceRGB)
                new.Filter = pikepdf.Name.DCTDecode
                page.Resources.XObject[name] = new
        pdf.save(path)


def fast_ocr(src: Path, dst: Path, opt: dict) -> bool:
    """Read the pages with PP-OCR. False if this scan needs Tesseract instead.

    A separate process gives its memory back after each scan and cannot stop the app.
    """
    if not set(opt["ocr_language"].split("+")) <= FAST_LANGUAGES:
        return False
    cmd = ["nice", "-n", "10", sys.executable, str(Path(__file__).with_name("fast_ocr.py")),
           str(src), str(dst)]
    cmd += [name for name, on in (("deskew", opt["deskew"]), ("rotate", opt["rotate_pages"])) if on]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        if res.returncode == 0 and dst.exists():
            return True
        reason = (res.stderr.strip().splitlines() or [f"code {res.returncode}"])[-1]
    except (OSError, subprocess.TimeoutExpired) as exc:
        reason = str(exc)
    log.warning(t("slow_ocr", reason[-200:]))
    dst.unlink(missing_ok=True)
    return False


def ocr_jobs() -> int:
    """Pages read at the same time: half of the processor cores, the rest stays with Home Assistant."""
    return max(1, (os.cpu_count() or 1) // 2)


def run_ocr(src: Path, dst: Path, opt: dict) -> None:
    if fast_ocr(src, dst, opt):
        return
    cmd = ["nice", "-n", "15", "ocrmypdf", "--quiet", "--jobs", str(ocr_jobs()), "--output-type", "pdf",
           "--optimize", "1", "--tesseract-timeout", "180", "-l", opt["ocr_language"]]
    if opt["deskew"]:
        cmd.append("--deskew")
    if opt["rotate_pages"]:
        cmd.append("--rotate-pages")
    res = subprocess.run([*cmd, str(src), str(dst)], capture_output=True, text=True, timeout=3600)
    if res.returncode or not dst.exists():
        raise RuntimeError(f"OCR {res.returncode}: {res.stderr.strip()[-400:]}")


def check_target(target: Path, share: Path = Path("/share")) -> None:
    """Raise OSError unless target is a folder on mounted storage."""
    if not target.is_dir():
        raise OSError(t("no_folder", target))
    # An unmounted NAS can leave an empty local folder behind. Writing there
    # would quietly fill the Home Assistant disk, so compare the devices.
    if target.is_relative_to(share) and target.stat().st_dev == share.stat().st_dev:
        raise OSError(t("not_mounted", target))


class Worker:
    def __init__(self, data: Path, opt: dict, notify, state=None) -> None:
        self.opt, self.notify, self.state = opt, notify, state
        self.inbox, self.outbox, self.originals, self.tmp = (
            data / n for n in ("inbox", "outbox", "originals", "tmp"))
        shutil.rmtree(self.tmp, ignore_errors=True)
        for d in (self.inbox, self.outbox, self.originals, self.tmp):
            d.mkdir(parents=True, exist_ok=True)
        self.late_reported = False
        self.last_problem = ""

    @property
    def target(self) -> Path:
        """Chosen folder, or the only NAS storage. Looked up each time, as the NAS may come later."""
        chosen = storage_path(self.opt["output_dir"])
        if chosen:
            return chosen
        found = find_storage()
        if len(found) == 1:
            return found[0]
        if not found:
            raise OSError(t("no_storage"))
        raise OSError(t("many_storages", ", ".join(f.name for f in found)))

    def process(self, raw: Path) -> None:
        started = time.monotonic()
        log.info(t("processing", raw.name))
        step, out = self.tmp / "pages.pdf", self.tmp / "ocr.pdf"
        for f in (step, out):
            f.unlink(missing_ok=True)
        kept, removed, searchable = 0, 0, bool(self.opt["ocr"])
        try:
            if self.opt["skip_blank_pages"]:
                kept, removed = drop_blank_pages(raw, step, self.opt["blank_threshold"])
            else:
                shutil.copyfile(raw, step)
                with pikepdf.open(raw) as pdf:
                    kept, removed = len(pdf.pages), 0
            if self.opt["ocr"]:
                run_ocr(step, out, self.opt)
            else:
                step.replace(out)
            if self.opt["dpi"] != self.opt["scan_dpi"]:
                shrink_images(out, self.opt["dpi"], self.opt["scan_dpi"])
            log.info(t("processed", raw.name, kept, removed, time.monotonic() - started))
        except Exception as exc:  # keep the scan even if OCR fails
            log.exception(t("failed", raw.name))
            self.notify(t("failed_title"), f"{raw.name}: {exc}")
            shutil.copyfile(raw, out)
            searchable = False
        if self.state:
            self.state.add_scan(raw.name, kept, removed, searchable)
        out.replace(self.outbox / raw.name)
        raw.replace(self.originals / raw.name)

    def done(self, pdf: Path) -> None:
        if self.state:
            self.state.mark_saved(pdf.name)
        pdf.unlink()

    def deliver(self, pdf: Path, target: Path) -> None:
        name = target / pdf.name
        n = 1
        while name.exists():
            if filecmp.cmp(pdf, name, shallow=False):  # delivered before a restart
                self.done(pdf)
                return
            n += 1
            name = target / f"{pdf.stem}_{n}.pdf"
        part = target / f".{name.name}.part"
        try:
            shutil.copyfile(pdf, part)
            if not filecmp.cmp(pdf, part, shallow=False):
                raise OSError(t("copy_differs"))
            os.rename(part, name)
        except OSError:
            try:
                part.unlink(missing_ok=True)
            except OSError:
                pass
            raise
        self.done(pdf)
        log.info(t("saved", name))

    def deliver_all(self) -> None:
        waiting = sorted(self.outbox.glob("*.pdf"))
        if not waiting:
            self.late_reported, self.last_problem = False, ""
            return
        try:
            target = self.target
            check_target(target)
            for pdf in waiting:
                self.deliver(pdf, target)
        except OSError as exc:
            if str(exc) != self.last_problem:
                self.last_problem = str(exc)
                log.warning(t("nas_problem", len(waiting), exc))
            age = time.time() - waiting[0].stat().st_mtime
            if age > LATE_AFTER and not self.late_reported:
                self.late_reported = True
                self.notify(t("nas_title"), t("nas_body", len(waiting), exc))

    def clean_originals(self) -> None:
        limit = time.time() - self.opt["keep_originals_days"] * 86400
        for f in self.originals.glob("*.pdf"):
            if f.stat().st_mtime < limit:
                f.unlink()

    def step(self) -> None:
        for raw in sorted(self.inbox.glob("scan_*.pdf")):
            if self.state:
                self.state.start_processing(raw.name)
            try:
                self.process(raw)
                self.deliver_all()
            finally:
                if self.state:
                    self.state.stop_processing()
        self.deliver_all()

    def run(self) -> None:
        next_clean = 0.0
        while True:
            try:
                self.step()
                if time.monotonic() >= next_clean:
                    self.clean_originals()
                    next_clean = time.monotonic() + 3600
            except Exception:
                log.exception(t("worker_error"))
                time.sleep(10)
            time.sleep(2)

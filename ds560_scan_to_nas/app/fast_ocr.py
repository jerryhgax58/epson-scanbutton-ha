"""Searchable PDFs with PP-OCR (RapidOCR), several times faster than Tesseract on Chinese pages.

The models are part of the rapidocr package, so nothing is downloaded. The page
image is placed at the right angle instead of being drawn again, which keeps
every detail and saves most of the time.
"""
from __future__ import annotations

import io
import math
import os
import re
import statistics
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import pikepdf
from PIL import Image
from pikepdf import Dictionary, Name

LANGUAGES = {"chi_tra", "chi_sim", "eng", "jpn", "deu", "fra", "spa", "ita", "por", "nld"}
GOOD = 0.85  # upright text reads at about 0.99, turned pages at about 0.6
JPEG_QUALITY = 75
_reader = None


@dataclass
class Line:
    corners: list  # top left, top right, bottom right, bottom left; in pixels
    text: str
    score: float

    def side(self, a: int, b: int) -> float:
        return math.dist(self.corners[a], self.corners[b])

    @property
    def tall(self) -> bool:
        return self.side(0, 3) > 1.5 * self.side(0, 1)


def threads() -> int:
    """All processor cores but one, which stays with Home Assistant."""
    return max(1, (os.cpu_count() or 1) - 1)


def read(image: Image.Image) -> list[Line]:
    global _reader
    import numpy as np
    if _reader is None:
        from rapidocr import RapidOCR
        _reader = RapidOCR(params={
            "Global.log_level": "error", "Global.use_cls": False,
            "Global.max_side_len": 7100,  # keep small print sharp
            "Det.limit_type": "max", "Det.limit_side_len": 1600,
            "EngineConfig.onnxruntime.intra_op_num_threads": threads(),
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        })
    # A plain copy: OpenCV would otherwise copy the whole page for every line.
    found = _reader(np.ascontiguousarray(np.asarray(image.convert("RGB"))[:, :, ::-1]))
    if found.boxes is None:
        return []
    return [Line(box, "".join(c for c in text if c.isprintable()), score)
            for box, text, score in zip(found.boxes.tolist(), found.txts, found.scores)]


def score(lines: list[Line]) -> float:
    """Average certainty per character."""
    return sum(len(x.text) * x.score for x in lines) / max(1, sum(len(x.text) for x in lines))


def suspicious(lines: list[Line]) -> bool:
    return bool(lines) and (score(lines) < GOOD or sum(x.tall for x in lines) * 2 > len(lines))


def turn_needed(image: Image.Image) -> int:
    """Degrees to turn the page clockwise, as seen by Tesseract. 0 if unsure."""
    small = image.convert("L")
    small.thumbnail((1800, 1800))
    buf = io.BytesIO()
    small.save(buf, "PNG", compress_level=1)
    try:
        out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "0", "--dpi", "150"],
                             input=buf.getvalue(), capture_output=True, timeout=60).stdout.decode()
        return int(re.search(r"Rotate: (\d+)", out)[1])
    except (OSError, TypeError, subprocess.TimeoutExpired):
        return 0


def tilt(lines: list[Line]) -> float:
    """Slope of the text lines in degrees. 0 if there is too little text to tell."""
    angles = [math.degrees(math.atan2(x.corners[1][1] - x.corners[0][1],
                                      x.corners[1][0] - x.corners[0][0]))
              for x in lines if not x.tall and x.side(0, 1) > 8 * x.side(0, 3)]
    angle = statistics.median(angles) if len(angles) >= 3 else 0.0
    return angle if 0.1 <= abs(angle) <= 10 else 0.0


def _runs(text: str) -> list[tuple[str, int]]:
    """Pieces of equal character width, with that width: Chinese is twice as wide as Latin."""
    return [(m[0], 2 if m[1] else 1)
            for m in re.finditer(r"([\u1100-\u11ff\u2e80-\ud7ff\uf900-\ufaff\uff01-\uff60]+)|[^\u1100-\u11ff"
                                 r"\u2e80-\ud7ff\uf900-\ufaff\uff01-\uff60]+", text)]


def text_layer(lines: list[Line], to_page) -> bytes:
    """Invisible text over the image. to_page turns pixels into PDF points."""
    out = ["BT 3 Tr"]
    for line in lines:
        text = unicodedata.normalize("NFC", line.text)
        if not text.strip():
            continue
        c = [to_page(*p) for p in line.corners]
        start, end, top = (c[0], c[3], c[1]) if line.tall else (c[3], c[2], c[0])
        length, size = math.dist(start, end), math.dist(start, top)
        if length < 1 or size < 1:
            continue
        ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
        runs = _runs(text)
        unit, at = length / sum(len(t) * w for t, w in runs), 0.0
        out.append(f"/OCR {size:.2f} Tf")
        for part, width in runs:
            x, y = start[0] + at * ux, start[1] + at * uy
            # every glyph is half as wide as the font size
            out.append(f"{200 * width * unit / size:.2f} Tz {ux:.5f} {uy:.5f} {-uy:.5f} {ux:.5f} "
                       f"{x:.2f} {y:.2f} Tm <{part.encode('utf-16-be').hex()}> Tj")
            at += len(part) * width * unit
    return "\n".join([*out, "ET"]).encode()


def glyphless_font(pdf: pikepdf.Pdf) -> pikepdf.Object:
    """The empty font that OCRmyPDF and Tesseract use for invisible text."""
    paths = [files("ocrmypdf") / "data" / "pdf.ttf",
             *Path("/usr/share/tesseract-ocr").glob("*/tessdata/pdf.ttf")]
    data = next(p for p in paths if p.is_file()).read_bytes()
    unicode_map = (b"/CIDInit /ProcSet findresource begin 12 dict begin begincmap\n"
                   b"/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n"
                   b"/CMapName /Adobe-Identity-UCS def /CMapType 2 def\n"
                   b"1 begincodespacerange <0000> <FFFF> endcodespacerange\n"
                   b"1 beginbfrange <0000> <FFFF> <0000> endbfrange\n"
                   b"endcmap CMapName currentdict /CMap defineresource pop end end")
    descriptor = pdf.make_indirect(Dictionary(
        Type=Name.FontDescriptor, FontName=Name.GlyphLessFont, Flags=5, FontBBox=[0, 0, 500, 1000],
        Ascent=1000, Descent=-1, CapHeight=1000, ItalicAngle=0, StemV=80,
        FontFile2=pdf.make_stream(data, Length1=len(data))))
    child = pdf.make_indirect(Dictionary(
        Type=Name.Font, Subtype=Name.CIDFontType2, BaseFont=Name.GlyphLessFont, DW=500,
        CIDSystemInfo=Dictionary(Registry="Adobe", Ordering="Identity", Supplement=0),
        CIDToGIDMap=pdf.make_stream(b"\x00\x01" * 65536), FontDescriptor=descriptor))
    return pdf.make_indirect(Dictionary(
        Type=Name.Font, Subtype=Name.Type0, BaseFont=Name.GlyphLessFont, Encoding=Name("/Identity-H"),
        DescendantFonts=[child], ToUnicode=pdf.make_stream(unicode_map)))


def _placement(width: float, height: float, turn: int, angle: float):
    """Page size, image matrix and pixel function for a page turned clockwise and straightened."""
    page_w, page_h = (height, width) if turn in (90, 270) else (width, height)
    a = math.radians(angle - turn)
    cos, sin = math.cos(a), math.sin(a)

    def move(x: float, y: float) -> tuple[float, float]:  # around the middle of the page
        x, y = x - width / 2, y - height / 2
        return x * cos - y * sin + page_w / 2, x * sin + y * cos + page_h / 2
    e, f = move(0, 0)
    return (page_w, page_h), (width * cos, width * sin, -height * sin, height * cos, e, f), move


def _recompress(pdf: pikepdf.Pdf, raw: pikepdf.Object, image: Image.Image) -> None:
    """Store a scanned JPEG again if that makes it smaller."""
    if image.mode not in ("L", "RGB") or raw.get(Name.Filter) != Name.DCTDecode:
        return
    buf = io.BytesIO()
    image.save(buf, "JPEG", quality=JPEG_QUALITY)
    if buf.tell() < 0.9 * len(raw.read_raw_bytes()):
        raw.write(buf.getvalue(), filter=Name.DCTDecode)


def make_searchable(src: Path, dst: Path, deskew: bool, rotate: bool) -> None:
    with pikepdf.open(src) as pdf:
        font = glyphless_font(pdf)
        for page in pdf.pages:
            (name, raw), = page.images.items()
            image = pikepdf.PdfImage(raw).as_pil_image()
            seen, turn, lines = image, 0, read(image)
            if rotate and suspicious(lines):
                turn = turn_needed(image)
                if turn:
                    turned = image.rotate(-turn, expand=True)
                    again = read(turned)
                    if score(again) >= score(lines) - 0.05:
                        seen, lines = turned, again
                    else:
                        turn = 0
            angle = tilt(lines) if deskew else 0.0
            width, height = (float(v) for v in list(page.mediabox)[2:])
            size, matrix, _ = _placement(width, height, turn, angle)
            # The text was read on the turned image, so it only needs straightening.
            _, _, move = _placement(*size, 0, angle)
            sx, sy = size[0] / seen.width, size[1] / seen.height
            layer = text_layer(lines, lambda x, y: move(x * sx, size[1] - y * sy))
            _recompress(pdf, raw, image)
            place = "q %.5f %.5f %.5f %.5f %.3f %.3f cm %s Do Q\n" % (*matrix, name)
            page.mediabox = [0, 0, round(size[0], 2), round(size[1], 2)]
            page.Contents = pdf.make_stream(place.encode() + layer)
            page.Resources.Font = Dictionary(OCR=font)
        pdf.save(dst, compress_streams=True)


if __name__ == "__main__":  # fast_ocr.py SOURCE TARGET [deskew] [rotate]
    make_searchable(Path(sys.argv[1]), Path(sys.argv[2]),
                    "deskew" in sys.argv[3:], "rotate" in sys.argv[3:])

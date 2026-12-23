"""Settings on the sidebar page. fields.json describes them; a test keeps it equal to config.yaml."""
from __future__ import annotations

import ipaddress
import json
import re
from pathlib import Path

FIELDS = json.loads(Path(__file__).with_name("fields.json").read_text(encoding="utf-8"))


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _valid(field: dict, value, current, storages: list[str]) -> bool:
    kind = field["kind"]
    if kind == "bool":
        return isinstance(value, bool)
    if kind == "number":
        whole = field["step"] != 1 or isinstance(value, int)
        return _is_number(value) and whole and field["min"] <= value <= field["max"]
    if kind == "choice":
        return value in [c["value"] for c in field["choices"]]
    if kind == "multi":
        allowed = [c["value"] for c in field["choices"]]
        return isinstance(value, list) and all(v in allowed for v in value)
    if not isinstance(value, str):
        return False
    if kind == "notify":
        return bool(re.fullmatch(r"[a-z0-9_]+", value))
    if value == current or value == "auto":
        return True
    if kind == "folder":
        return value in storages
    try:
        ipaddress.IPv4Address(value)
        return True
    except ValueError:
        return False


def problems(changes: dict, current: dict, storages: list[str]) -> list[str]:
    """Names of settings that are unknown or have a wrong value."""
    fields = {f["key"]: f for f in FIELDS}
    bad = [k for k, v in changes.items()
           if k not in fields or not _valid(fields[k], v, current.get(k), storages)]
    merged = {**current, **changes}
    if merged["ocr"] and not merged["ocr_languages"] and not merged["more_ocr_languages"]:
        bad.append("ocr_languages")
    return bad

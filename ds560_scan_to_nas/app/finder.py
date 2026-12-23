"""Find the scanner and the mounted NAS storage, so that users need not type addresses."""
from __future__ import annotations

import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PORT = 1865
SHARE = Path("/share")
AUTO = ("", "auto")


def is_scanner(host: str, port: int = PORT, timeout: float = 1.5) -> bool:
    """Epson network scanners send a greeting ("IS", type 0x8000) right after connecting."""
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            data = b""
            while len(data) < 4:
                chunk = sock.recv(4 - len(data))
                if not chunk:
                    return False
                data += chunk
            return data == b"IS\x80\x00"
    except OSError:
        return False


def home_networks(info: dict) -> list[str]:
    """IPv4 networks of the Home Assistant machine, from Supervisor's /network/info."""
    found = []
    for interface in info.get("interfaces") or []:
        if not interface.get("enabled", True):
            continue
        for address in (interface.get("ipv4") or {}).get("address") or []:
            net = ipaddress.ip_interface(address).network
            if net.prefixlen < 22:  # very large network: only look nearby
                net = ipaddress.ip_network(f"{address.split('/')[0]}/24", strict=False)
            if str(net) not in found:
                found.append(str(net))
    return found


def find_scanners(networks: list[str], port: int = PORT) -> list[str]:
    hosts = [str(h) for n in networks for h in ipaddress.ip_network(n).hosts()]
    with ThreadPoolExecutor(64) as pool:
        return [h for h, ok in zip(hosts, pool.map(lambda h: is_scanner(h, port), hosts)) if ok]


def find_storage(share: Path = SHARE) -> list[Path]:
    """Storage added in Home Assistant: folders in /share that are on another device."""
    found = []
    try:
        for folder in sorted(share.iterdir()):
            try:
                if folder.is_dir() and folder.stat().st_dev != share.stat().st_dev:
                    found.append(folder)
            except OSError:
                pass
    except OSError:
        pass
    return found


def storage_path(setting: str, share: Path = SHARE) -> Path | None:
    """Folder for a setting. "scans" means /share/scans. None = automatic."""
    setting = setting.strip()
    if setting.lower() in AUTO:
        return None
    return Path(setting) if setting.startswith("/") else share / setting

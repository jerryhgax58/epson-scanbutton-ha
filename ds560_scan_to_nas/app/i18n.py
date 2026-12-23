"""Log and notification texts in English and Hong Kong Chinese."""
from __future__ import annotations

import re

_lang = 0  # 0 = English, 1 = Chinese


def set_language(choice: str, ha_language: str = "") -> None:
    global _lang
    chinese = choice == "繁體中文" or (
        choice == "auto" and ha_language.lower() in ("zh-hant", "zh-hk", "zh-tw"))
    _lang = int(chinese)


TEXT = {
    "warning": ("Warning: ", "注意："),
    "error": ("Error: ", "錯誤："),
    "test_mode": ("Test mode: button presses are only logged, nothing is scanned",
                  "測試模式：按下按鈕只會寫入記錄，不會掃描"),
    "target_ok": ("Save location is fine: {}", "儲存位置正常：{}"),
    "target_bad": ("Problem with the save location: {}. Check Settings > System > Storage",
                   "儲存位置有問題：{}。請檢查「設定 > 系統 > 儲存空間」"),
    "no_folder": ("folder not found: {}", "找不到資料夾 {}"),
    "no_storage": ("no NAS storage found. Add one with usage Share",
                   "找不到 NAS 儲存空間，請先加入，用途選「分享」"),
    "many_storages": ("several storages found. Enter one of these names as the save location: {}",
                      "找到多個儲存空間，請在「PDF 儲存位置」填寫其中一個名稱：{}"),
    "searching": ("Looking for the scanner on {}", "正在 {} 尋找掃描器"),
    "found": ("Scanner found at {}", "已找到掃描器：{}"),
    "many_scanners": ("Several EPSON devices found: {}. Using the first. If that is wrong, enter the right address",
                      "找到多部 EPSON 裝置：{}。現使用第一部，如不正確，請自行填寫地址"),
    "none_found": ("No scanner found. Is it on and connected to Wi-Fi? Trying again in 1 minute",
                   "找不到掃描器，請確認已開機並連接 Wi-Fi，1 分鐘後重試"),
    "moved": ("The scanner moved to {}, reconnecting", "掃描器的地址已改為 {}，正在重新連接"),
    "restart_failed": ("Could not restart. Please restart the app on the Info tab: {}",
                       "未能重新啟動，請到「資訊」分頁自行重新啟動：{}"),
    "page_failed": ("The sidebar page is not available: {}", "未能開啟側邊欄頁面：{}"),
    "not_mounted": ("the NAS is not connected at {}", "NAS 尚未連接（{}）"),
    "processing": ("Processing {}", "開始處理 {}"),
    "dark": ("Dark area per page: {}", "每頁深色部分：{}"),
    "processed": ("Processed {}: {} pages kept, {} blank skipped, {:.0f} s",
                  "處理完成：{}，保留 {} 頁，跳過 {} 頁空白頁，用時 {:.0f} 秒"),
    "failed": ("Processing failed. Saving {} without searchable text",
               "處理失敗，仍會儲存 {}，但無法搜尋文字"),
    "slow_ocr": ("Fast text recognition is not available, using the slower one: {}",
                 "未能使用快速文字辨認，改用較慢的方式：{}"),
    "failed_title": ("Scan saved without searchable text", "掃描檔已儲存，但無法搜尋文字"),
    "copy_differs": ("the copy on the NAS differs from the original",
                     "NAS 上的檔案與原始檔案不符"),
    "saved": ("✔ Saved: {}", "✔ 已儲存：{}"),
    "nas_problem": ("{} scan(s) wait here and are saved later: {}",
                    "{} 個掃描檔暫存於本機，稍後會自動重試：{}"),
    "nas_title": ("Scans have not reached the NAS", "有掃描檔尚未存入 NAS"),
    "nas_body": ("{} file(s) waiting. {}", "{} 個檔案等待中。{}"),
    "worker_error": ("Unexpected error, carrying on", "程式發生錯誤，將繼續運作"),
    "notify_failed": ("Notification failed: {}", "發送通知失敗：{}"),
    "cancel_title": ("Scan cancelled", "掃描已取消"),
    "cancel_body": ("{}. Nothing was saved. Please scan the whole stack again.",
                    "{}。這次沒有儲存任何檔案，請重新掃描整疊文件。"),
    "daemon_stopped": ("Scan program stopped ({}), restarting in 10 s",
                       "掃描程式已停止（{}），10 秒後重新啟動"),
    "cause": ("Cause: {}", "原因：{}"),
    "technical": ("Technical detail: {}", "技術資料：{}"),
}


def t(key: str, *args) -> str:
    return TEXT[key][_lang].format(*args)


# The scan daemon logs in German. (pattern, English, Chinese), None = hide.
MESSAGES = [
    (r"DS-560-Daemon startet.*", "Starting, connecting to the scanner", "正在啟動，準備連接掃描器"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status OK", r"Connected to \2 at \1. Ready",
     r"已連接掃描器（\2，\1），可以按下按鈕"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status #ERRADF PE.*",
     r"Connected to \2 at \1. No paper loaded", r"已連接掃描器（\2，\1），進紙器沒有紙張"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status (.*)", r"Connected to \2 at \1, status \3",
     r"已連接掃描器（\2，\1），狀態：\3"),
    (r"Scan-Knopf gedrückt", "▶ Button pressed", "▶ 已按下按鈕"),
    (r"TRDT bestätigt.*", None, None),
    (r"Erste Bilddaten.*", None, None),
    (r"Seite IMGA (\d+) fertig.*", r"Sheet \1: front done", r"第 \1 張：正面完成"),
    (r"Seite IMGB (\d+) fertig.*", r"Sheet \1: back done", r"第 \1 張：背面完成"),
    (r"Scan fertig: (\d+) Seiten in ([\d.]+) s.*", r"Scan done: \1 sides in \2 s",
     r"掃描完成，共 \1 面，用時 \2 秒"),
    (r"Scan ohne Seiten.*", "Nothing scanned. Is there paper in the feeder?",
     "沒有掃描到內容，進紙器可能沒有紙張"),
    (r"Scan abgebrochen: (.*)", r"✖ Scan cancelled: \1", r"✖ 掃描已取消：\1"),
    (r"Unvollständige Seiten verworfen.*", "An unfinished page was dropped. Check the page count",
     "有頁面未完成掃描，已捨棄該頁，請核對頁數"),
    (r"JPEG ohne EOI.*", "One page image is incomplete. Check the PDF",
     "有一頁的影像不完整，請檢查 PDF"),
    (r"Scanner nicht erreichbar.*", "Scanner not found. It may be off or asleep. Retrying",
     "找不到掃描器，可能已關機或進入休眠，將持續重試"),
    (r"Scanner wieder erreichbar.*", "Scanner found again", "已重新找到掃描器"),
    (r"Scanner beendet die Sitzung.*", "Scanner closed the connection, reconnecting",
     "掃描器已中斷連線，正在重新連接"),
    (r"Verbindung zu \S+ verloren.*", "Connection to the scanner lost, reconnecting",
     "與掃描器的連線中斷，正在重新連接"),
    (r"Sitzung mit \S+ abgebrochen, neuer Versuch in (\d+) s",
     r"Connection error, retrying in \1 s", r"連線發生錯誤，\1 秒後重試"),
    (r"Suche Scanner.*", "Looking for the scanner", "正在尋找掃描器"),
    (r"Unbekannte Benachrichtigung (.*)", r"Unknown message from the scanner (\1)",
     r"掃描器傳來未知訊息（\1）"),
    (r"Unerwarteter Rahmen im Leerlauf: (.*)", r"Unexpected data from the scanner (\1)",
     r"掃描器傳來非預期資料（\1）"),
]
REASONS = [
    (r"Scanner meldet Fehler: (ADF PJ.*)", r"paper jam (\1)", r"卡紙（\1）"),
    (r"Scanner meldet Fehler: (ADF OPN.*)", r"cover open (\1)", r"機蓋未關好（\1）"),
    (r"Scanner meldet Fehler: (ADF D.*)", r"two sheets stuck together (\1)",
     r"兩張紙黏在一起進紙（\1）"),
    (r"Scanner meldet Fehler: (.*)", r"scanner error (\1)", r"掃描器發生錯誤（\1）"),
    (r"PARA abgelehnt: (.*)", r"the scanner refused the settings (\1)",
     r"掃描器不接受設定（\1）"),
    (r"Scanner liefert keine Daten mehr", "the scanner stopped sending data",
     "掃描器停止傳送資料"),
    (r"Daten für .* ohne Seitenanfang", "incomplete data from the scanner",
     "掃描器傳來的資料不完整"),
]
# Last line of a Python error from the daemon. Its stack lines are hidden.
ERRORS = [
    (r".*Lock abgelehnt.*", "another program is using the scanner. Quit Epson Scan 2 on every computer",
     "掃描器正被另一個程式使用，請關閉所有電腦上的 Epson Scan 2"),
    (r".*BUSY.*", "the scanner stays busy. Switch it off and on", "掃描器持續忙碌，請關機後再開機"),
    (r".*Scanner hat die Verbindung geschlossen.*", "the scanner closed the connection",
     "掃描器主動中斷連線"),
    (r".*(Antwortlänge|Antwort auf|kein ACK|keine Begrüßung|erwartet 0x|kein IS-Header|"
     r"unerwartete Header|ESC/I-2).*", "unexpected reply from the scanner, reconnecting",
     "掃描器的回覆無法識別，正在重新連接"),
    (r".*(erlaubt:|scanner\.host).*", "a setting is wrong. Check the Configuration tab",
     "設定有誤，請檢查「設定」頁"),
    (r"Signal \d+$", "stopped", "已停止"),
]
LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ ([A-Z]+) [\w.]+: (.*)$")


def level(name: str) -> str:
    return {"WARNING": t("warning"), "ERROR": t("error")}.get(name, "")


def translate(line: str) -> tuple[str | None, str | None]:
    """Daemon log line -> (text to show or None, reason if a scan was cancelled)."""
    m = LINE.match(line)
    if not m:
        if not line.strip() or line.startswith((" ", "Traceback", "During handling", "The above")):
            return None, None
        for pattern, *words in ERRORS:
            if re.match(pattern, line):
                return t("cause", words[_lang]), None
        return t("technical", line), None
    when, name, text = m.groups()
    cancelled = None
    for pattern, *words in MESSAGES:
        found = re.match(pattern, text)
        if not found:
            continue
        if words[_lang] is None:
            return None, None
        for reason, *said in REASONS:
            new = re.sub(reason, said[_lang], text)
            if new != text:
                text, found = new, re.match(pattern, new)
                break
        if text.startswith("Scan abgebrochen: "):
            cancelled = found.group(1)
        text = found.expand(words[_lang])
        break
    return f"{when} {level(name)}{text}", cancelled

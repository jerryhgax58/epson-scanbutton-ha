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
                  "而家係測試模式：撳掣只會記錄，唔會 scan"),
    "target_ok": ("Save location is fine: {}", "儲存位置正常：{}"),
    "target_bad": ("Problem with the save location: {}. Check Settings > System > Storage",
                   "儲存位置有問題：{}。請檢查「設定 > 系統 > 儲存空間」"),
    "no_folder": ("folder not found: {}", "搵唔到資料夾 {}"),
    "not_mounted": ("the NAS is not connected at {}", "NAS 未連上（{}）"),
    "processing": ("Processing {}", "開始處理 {}"),
    "dark": ("Dark area per page: {}", "每頁深色部分：{}"),
    "processed": ("Processed {}: {} pages kept, {} blank removed, {:.0f} s",
                  "處理完成：{}，保留 {} 頁，刪走 {} 頁白頁，用咗 {:.0f} 秒"),
    "failed": ("Processing failed. Saving {} without searchable text",
               "處理失敗，照樣儲存 {}，但冇得搜尋文字"),
    "failed_title": ("Scan saved without searchable text", "Scan 已儲存，但冇得搜尋文字"),
    "copy_differs": ("the copy on the NAS differs from the original",
                     "NAS 上面嘅檔案同原檔唔一樣"),
    "saved": ("✔ Saved: {}", "✔ 已儲存：{}"),
    "nas_problem": ("{} scan(s) wait here and are saved later: {}",
                    "{} 個 scan 暫時留喺本機，會自動再試：{}"),
    "nas_title": ("Scans have not reached the NAS", "有 scan 未入到 NAS"),
    "nas_body": ("{} file(s) waiting. {}", "{} 個檔案等緊。{}"),
    "worker_error": ("Unexpected error, carrying on", "程式出錯，會繼續運作"),
    "notify_failed": ("Notification failed: {}", "發送通知失敗：{}"),
    "cancel_title": ("Scan cancelled", "Scan 取消咗"),
    "cancel_body": ("{}. Nothing was saved. Please scan the whole stack again.",
                    "{}。今次冇儲存任何嘢，請成疊重新 scan。"),
    "daemon_stopped": ("Scan program stopped ({}), restarting in 10 s",
                       "Scan 程式停咗（{}），10 秒後重新啟動"),
    "cause": ("Cause: {}", "原因：{}"),
    "technical": ("Technical detail: {}", "技術資料：{}"),
}


def t(key: str, *args) -> str:
    return TEXT[key][_lang].format(*args)


# The scan daemon logs in German. (pattern, English, Chinese), None = hide.
MESSAGES = [
    (r"DS-560-Daemon startet.*", "Starting, connecting to the scanner", "啟動緊，準備連接 scanner"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status OK", r"Connected to \2 at \1. Ready",
     r"已連接 scanner（\2，\1），可以撳掣"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status #ERRADF PE.*",
     r"Connected to \2 at \1. No paper loaded", r"已連接 scanner（\2，\1），入紙位未有紙"),
    (r"Sitzung offen mit (\S+): ([^,]+), Status (.*)", r"Connected to \2 at \1, status \3",
     r"已連接 scanner（\2，\1），狀態：\3"),
    (r"Scan-Knopf gedrückt", "▶ Button pressed", "▶ 收到撳掣"),
    (r"TRDT bestätigt.*", None, None),
    (r"Erste Bilddaten.*", None, None),
    (r"Seite IMGA (\d+) fertig.*", r"Sheet \1: front done", r"第 \1 張：正面完成"),
    (r"Seite IMGB (\d+) fertig.*", r"Sheet \1: back done", r"第 \1 張：底面完成"),
    (r"Scan fertig: (\d+) Seiten in ([\d.]+) s.*", r"Scan done: \1 sides in \2 s",
     r"Scan 完成，一共 \1 面，用咗 \2 秒"),
    (r"Scan ohne Seiten.*", "Nothing scanned. Is there paper in the feeder?",
     "冇 scan 到嘢，入紙位可能冇紙"),
    (r"Scan abgebrochen: (.*)", r"✖ Scan cancelled: \1", r"✖ Scan 取消：\1"),
    (r"Unvollständige Seiten verworfen.*", "An unfinished page was dropped. Check the page count",
     "有頁面未 scan 完，已經放棄嗰頁，請對一對頁數"),
    (r"JPEG ohne EOI.*", "One page image is incomplete. Check the PDF",
     "有一頁嘅圖像唔完整，請檢查個 PDF"),
    (r"Scanner nicht erreichbar.*", "Scanner not found. It may be off or asleep. Retrying",
     "搵唔到 scanner，可能熄咗機或者瞓咗，會一直再試"),
    (r"Scanner wieder erreichbar.*", "Scanner found again", "搵返 scanner"),
    (r"Scanner beendet die Sitzung.*", "Scanner closed the connection, reconnecting",
     "Scanner 斷咗線，重新連接"),
    (r"Verbindung zu \S+ verloren.*", "Connection to the scanner lost, reconnecting",
     "同 scanner 斷咗線，重新連接"),
    (r"Sitzung mit \S+ abgebrochen, neuer Versuch in (\d+) s",
     r"Connection error, retrying in \1 s", r"連線出錯，\1 秒後再試"),
    (r"Suche Scanner.*", "Looking for the scanner", "搵緊 scanner"),
    (r"Unbekannte Benachrichtigung (.*)", r"Unknown message from the scanner (\1)",
     r"Scanner 傳嚟未知訊息（\1）"),
    (r"Unerwarteter Rahmen im Leerlauf: (.*)", r"Unexpected data from the scanner (\1)",
     r"Scanner 傳嚟意外資料（\1）"),
]
REASONS = [
    (r"Scanner meldet Fehler: (ADF PJ.*)", r"paper jam (\1)", r"夾紙（\1）"),
    (r"Scanner meldet Fehler: (ADF OPN.*)", r"cover open (\1)", r"個蓋未閂好（\1）"),
    (r"Scanner meldet Fehler: (ADF D.*)", r"two sheets stuck together (\1)",
     r"兩張紙黐埋一齊入機（\1）"),
    (r"Scanner meldet Fehler: (.*)", r"scanner error (\1)", r"scanner 出錯（\1）"),
    (r"PARA abgelehnt: (.*)", r"the scanner refused the settings (\1)",
     r"scanner 唔接受設定（\1）"),
    (r"Scanner liefert keine Daten mehr", "the scanner stopped sending data",
     "scanner 冇再傳資料"),
    (r"Daten für .* ohne Seitenanfang", "incomplete data from the scanner",
     "scanner 傳嚟嘅資料唔完整"),
]
# Last line of a Python error from the daemon. Its stack lines are hidden.
ERRORS = [
    (r".*Lock abgelehnt.*", "another program is using the scanner. Quit Epson Scan 2 on every computer",
     "Scanner 被另一個程式佔用，請閂咗所有電腦嘅 Epson Scan 2"),
    (r".*BUSY.*", "the scanner stays busy. Switch it off and on", "Scanner 一直話忙緊，請熄機再開"),
    (r".*Scanner hat die Verbindung geschlossen.*", "the scanner closed the connection",
     "Scanner 主動斷咗線"),
    (r".*(Antwortlänge|Antwort auf|kein ACK|keine Begrüßung|erwartet 0x|kein IS-Header|"
     r"unerwartete Header|ESC/I-2).*", "unexpected reply from the scanner, reconnecting",
     "Scanner 回覆咗睇唔明嘅資料，會重新連接"),
    (r".*(erlaubt:|scanner\.host).*", "a setting is wrong. Check the Configuration tab",
     "設定有錯，請檢查「設定」頁"),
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

# DS-560 Scan to NAS

[English](#english)

> **鳴謝原作者：** 本項目建基於 [Stefan Bogdanski](https://github.com/bogdanskistefan) 的 [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。
> 他研究出掃描器如何透過 Wi-Fi 通訊，並編寫了負責通訊的程式。
> 本項目在他的成果上，加入 Home Assistant App、OCR 及頁面整理功能。

這是專為 Epson DS-560 文件掃描器而設的 Home Assistant App。按下掃描器的按鈕，可搜尋的 PDF 便會自動存入 NAS，無須開啟電腦。

使用 Epson 自家軟件時，電腦必須開啟 Epson Scan，才能透過 Wi-Fi 接收按鈕訊號。本 App 取代了那部電腦。

## 功能

- 透過 Wi-Fi 接收掃描器的按鈕訊號
- 雙面掃描，自動跳過空白頁
- 自動校正傾斜及轉正頁面
- OCR 支援 11 種語言，全部在您自己的裝置上處理
- NAS 關機時仍可掃描，恢復後自動補存
- 出現問題時，會在 Home Assistant 或手機上通知您

## 所需設備

- 一部已連接 Wi-Fi 並設定固定 IP 的 Epson DS-560
- 運行 Home Assistant OS 的 64 位元裝置（amd64 或 aarch64）
- NAS 或共用資料夾

其他 Epson 型號尚未測試。

## 安裝

[![加入 repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. 按上方按鈕，或在「設定 > Apps > App store > 選單 > Repositories」加入本 repository 的網址。
2. 安裝 **DS-560 Scan to NAS**。Home Assistant 會在您的裝置上即時建立程式，需要一些時間。
3. 按照 App 內「說明文件」（Documentation）分頁的步驟設定。

## 限制

- 進紙器每次最多放 50 張普通紙，紙張較厚時須減少。使用 600 dpi 時，建議每次不超過 20 張。
- 卡紙或兩張紙黏在一起時，整疊文件須重新掃描。
- 頁面會保留進紙器的完整闊度，因此單據等細小文件會有較闊的白邊。
- 掃描器同一時間只能連接一個程式，請關閉所有電腦上的 Epson Scan 2。
- 維護者只用一部掃描器測試過。請先核對最初幾次的 PDF，再棄置正本。

## 私隱與保安

- 掃描檔不會離開您的網絡。App 只會連接掃描器、您的儲存空間及 Home Assistant。
- 未經處理的原始檔案會在 Home Assistant 保留 30 日，沒有加密，日數可以更改。這些檔案不會納入 Home Assistant 備份。
- 掃描器本身的網絡協定沒有密碼，也沒有加密，請將它放在您信任的網絡。
- 回報問題時，請勿上載真實文件。

## 鳴謝

本項目分支自 Stefan Bogdanski 的
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。
他的程式在本 App 內原封不動地運行，亦可脫離 Home Assistant 獨立使用，詳見 [docs/daemon.md](docs/daemon.md)。
OCR 由 [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) 及
[Tesseract](https://github.com/tesseract-ocr/tesseract) 處理。

以 [Apache License 2.0](LICENSE) 授權，詳見 [NOTICE](NOTICE)。本項目與 Seiko Epson 無關。

---

## English

> **Credit:** built on [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by [Stefan Bogdanski](https://github.com/bogdanskistefan).
> He worked out how the scanner talks over Wi-Fi and wrote the program that does it.
> This fork adds the Home Assistant app, OCR and page clean-up around his work.

A Home Assistant app for the Epson DS-560 document scanner. Press the button on
the scanner and a searchable PDF appears on your NAS. No computer has to be on.

Epson's own software only reacts to the button over Wi-Fi while Epson Scan is
open on a computer. This app takes over that job.

### What it does

- Reacts to the scanner button over Wi-Fi
- Scans both sides and skips blank pages
- Straightens pages and turns them the right way up
- Adds searchable text (OCR) in 11 languages, all on your own device
- Holds on to scans while the NAS is off and saves them later
- Tells you in Home Assistant or on your phone when something goes wrong

### What you need

- An Epson DS-560 on Wi-Fi, with a fixed IP address
- Home Assistant OS on a 64-bit machine (amd64 or aarch64)
- A NAS or shared folder

Other Epson models are untested.

### Install

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. Press the button above, or add this repository's address in
   **Settings > Apps > App store > menu > Repositories**.
2. Install **DS-560 Scan to NAS**. Home Assistant builds it on your machine, so this takes a while.
3. Follow the steps on the app's **Documentation** tab.

### Limits

- The feeder holds up to 50 sheets of plain paper, fewer if the paper is thick. At 600 dpi, scan at most about 20 sheets at a time.
- A paper jam, or two sheets stuck together, cancels the whole stack.
- Pages keep the full feeder width, so receipts have wide margins.
- Only one program can use the scanner. Quit Epson Scan 2 everywhere.
- Tested by the maintainer with one scanner. Check your first scans before you throw paper away.

### Development

- `ds560_scan_to_nas/` is the Home Assistant app.
- `src/ds560/` is the original program. `ds560_scan_to_nas/app/ds560/` must stay an exact copy,
  because Home Assistant builds from the app folder only.

### Privacy and security

- Scans never leave your network. The app talks to the scanner, your storage and Home Assistant only.
- Untouched originals stay on the Home Assistant disk, unencrypted, for 30 days. You can change that.
  They are left out of Home Assistant backups.
- The scanner's own network protocol has no password or encryption. Keep it on a network you trust.
- Do not post real scans in bug reports.

### Credits

This is a fork of
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by Stefan Bogdanski,
who worked out how to talk to the scanner. His program runs unchanged inside this app and also works
without Home Assistant, see [docs/daemon.md](docs/daemon.md).
OCR is done by [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) and
[Tesseract](https://github.com/tesseract-ocr/tesseract).

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
Not affiliated with Seiko Epson.

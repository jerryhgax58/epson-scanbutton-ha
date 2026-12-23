# DS-560 Scan to NAS

[跳去中文說明](#中文說明)

> **Credit:** built on [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by [Stefan Bogdanski](https://github.com/bogdanskistefan).
> He worked out how the scanner talks over Wi-Fi and wrote the program that does it.
> This fork adds the Home Assistant app, OCR and page clean-up around his work.

A Home Assistant app for the Epson DS-560 document scanner. Press the button on
the scanner and a searchable PDF appears on your NAS. No computer has to be on.

Epson's own software only reacts to the button over Wi-Fi while Epson Scan is
open on a computer. This app takes over that job.

## What it does

- Reacts to the scanner button over Wi-Fi
- Scans both sides and removes blank pages
- Straightens pages and turns them the right way up
- Adds searchable text (OCR) in 11 languages, all on your own device
- Holds on to scans while the NAS is off and saves them later
- Tells you in Home Assistant or on your phone when something goes wrong

## What you need

- An Epson DS-560 on Wi-Fi, with a fixed IP address
- Home Assistant OS on a 64-bit machine (amd64 or aarch64)
- A NAS or shared folder

Other Epson models are untested.

## Install

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. Press the button above, or add this repository's address in
   **Settings > Apps > App store > menu > Repositories**.
2. Install **DS-560 Scan to NAS**. Home Assistant builds it on your machine, so this takes a while.
3. Follow the steps on the app's **Documentation** tab.

## Limits

- A paper jam, or two sheets stuck together, cancels the whole stack.
- Pages keep the full feeder width, so receipts have wide margins.
- Only one program can use the scanner. Quit Epson Scan 2 everywhere.
- Tested by the maintainer with one scanner. Check your first scans before you throw paper away.

## Development

- `ds560_scan_to_nas/` is the Home Assistant app.
- `src/ds560/` is the original program. `ds560_scan_to_nas/app/ds560/` must stay an exact copy,
  because Home Assistant builds from the app folder only.

## Privacy and security

- Scans never leave your network. The app talks to the scanner, your storage and Home Assistant only.
- Untouched originals stay on the Home Assistant disk, unencrypted, for 30 days. You can change that.
  They are left out of Home Assistant backups.
- The scanner's own network protocol has no password or encryption. Keep it on a network you trust.
- Do not post real scans in bug reports.

## Credits

This is a fork of
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by Stefan Bogdanski,
who worked out how to talk to the scanner. His program runs unchanged inside this app and also works
without Home Assistant, see [docs/daemon.md](docs/daemon.md).
OCR is done by [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) and
[Tesseract](https://github.com/tesseract-ocr/tesseract).

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
Not affiliated with Seiko Epson.

---

## 中文說明

> **鳴謝原作者：** 呢個項目建基於 [Stefan Bogdanski](https://github.com/bogdanskistefan) 嘅 [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。
> 佢研究出 scanner 點樣經 Wi-Fi 通訊，亦寫咗負責通訊嘅程式。
> 呢個 fork 喺佢嘅成果上面，加咗 Home Assistant App、OCR 同頁面整理。

俾 Epson DS-560 用嘅 Home Assistant App。撳一下 scanner 個掣，可以搜尋嘅 PDF 就會自動入 NAS，唔使開電腦。

Epson 自己嘅軟件要電腦開住 Epson Scan，先收到 Wi-Fi 撳掣。呢個 App 就係代替嗰部電腦。

### 有咩功能

- 經 Wi-Fi 接收 scanner 撳掣
- 雙面 scan，自動刪走白頁
- 自動執正同轉返正方向
- OCR 支援 11 種語言，全部喺你自己部機處理
- NAS 熄咗都可以 scan，恢復之後自動補存
- 出錯會喺 Home Assistant 或者手機通知你

### 需要咩

- 一部連咗 Wi-Fi、有固定 IP 嘅 Epson DS-560
- 行 Home Assistant OS 嘅 64 位元機（amd64 或 aarch64）
- NAS 或者共享資料夾

其他 Epson 型號未試過。

### 安裝

[![加入 repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. 撳上面個掣，或者喺「設定 > Apps > App store > 選單 > Repositories」加入呢個 repository 嘅網址。
2. 安裝 **DS-560 Scan to NAS**。Home Assistant 會喺你部機即場建立，要等一陣。
3. 喺儲存空間加入 NAS，用途揀「分享」。
4. 填 scanner 嘅 IP 同 PDF 儲存位置，例如 `/share/` 加上你改嘅儲存空間名。
5. 揀文件用咩語言，開測試模式，啟動 App。
6. 記錄出現「收到撳掣」之後，熄測試模式，再重新啟動。

放紙：有字嗰面向下，頂部先入。

### 限制

- 夾紙或者兩張紙黐埋，成疊要重新 scan。
- 單據等細紙會連埋闊邊。
- Scanner 同一時間只可以連一個程式，所以要閂咗所有電腦嘅 Epson Scan 2。
- 作者只用一部 scanner 試過。頭幾次要核對 PDF，先好掉正本。

### 私隱同安全

- Scan 唔會離開你屋企網絡。App 只會連 scanner、你嘅儲存空間同 Home Assistant。
- 未處理過嘅原檔會喺 Home Assistant 保留 30 日，冇加密，日數可以改。佢哋唔會放入 Home Assistant 備份。
- Scanner 本身嘅網絡協定冇密碼、冇加密，請放喺你信得過嘅網絡。
- 報告問題時，唔好貼真實文件。

### 鳴謝

呢個項目 fork 自 Stefan Bogdanski 嘅
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)，最難嘅 scanner 通訊部分係佢寫。
佢個程式亦可以唔經 Home Assistant 獨立使用，睇 [docs/daemon.md](docs/daemon.md)。
OCR 用 [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) 同
[Tesseract](https://github.com/tesseract-ocr/tesseract)。

用 [Apache License 2.0](LICENSE) 授權，詳情睇 [NOTICE](NOTICE)。同 Seiko Epson 冇關係。

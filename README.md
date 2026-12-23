# DS-560 Scan to NAS

[English](#english)

> **鳴謝原作者：** 本項目建基於 [Stefan Bogdanski](https://github.com/bogdanskistefan) 的 [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。
> 他研究出掃描器如何透過 Wi-Fi 通訊，並編寫了負責通訊的程式。
> 本項目在他的成果上，加入 Home Assistant App、OCR 及頁面整理功能。

這是專為 Epson DS-560 文件掃描器而設的 **Home Assistant** App，提供**中文介面、中文說明及中文 OCR**。按下掃描器的按鈕，可搜尋的 PDF 便會自動存入 NAS，無須開啟電腦。

使用 Epson 自家軟件時，電腦必須開啟 Epson Scan，才能透過 Wi-Fi 接收按鈕訊號。本 App 取代了那部電腦。

## 功能

- 透過 Wi-Fi 接收掃描器的按鈕訊號
- 雙面掃描，自動跳過空白頁
- 自動校正傾斜及轉正頁面
- 自動尋找掃描器及 NAS，無須輸入地址
- 側邊欄頁面顯示掃描器狀態及最近的掃描，並可更改全部設定
- OCR 支援 11 種語言，全部在您自己的裝置上處理
- NAS 關機時仍可掃描，恢復後自動補存
- 出現問題時，會在 Home Assistant 或手機上通知您

## 所需設備

- 一部 Epson DS-560，須連接 Wi-Fi 並設定固定 IP，步驟見下文
- 運行 Home Assistant OS 的 64 位元裝置（amd64 或 aarch64）
- NAS 或共用資料夾

其他 Epson 型號尚未測試。

## 開始之前：先連接掃描器

### 1. 將掃描器連接 Wi-Fi

如掃描器已連接家中 Wi-Fi，請跳到第 2 部分。只插 USB 線並不足夠，本 App 須透過 Wi-Fi 連接掃描器。

1. 在有 Wi-Fi 的電腦上，從 Epson 的 DS-560 支援網頁下載並安裝 **EpsonNet Config**。
2. 拔除掃描器的 USB 線，將連接模式開關撥至 **AP mode**，打開進紙托盤並開機。
3. 讓電腦連接掃描器的 Wi-Fi。名稱及密碼印在掃描器背面的標籤。期間電腦無法上網，屬正常情況。
4. 開啟 EpsonNet Config，選擇 DS-560，按 **Configuration**，再開啟 **Network Interface > Network > Basic (Wireless)**。
5. **Communication mode** 選 **Infrastructure**，填寫家中 Wi-Fi 的名稱、保安類型及密碼，按 **Transmit**。
6. 關閉掃描器，將開關撥回 **Wi-Fi**，再開機。Status 燈長亮代表已連線。
7. 將電腦重新連接至家中 Wi-Fi。

家中 Wi-Fi 須支援 **2.4 GHz** 及 **WPA2**。掃描器須與 Home Assistant 位於同一網絡，不要連接訪客網絡。

### 2. 找出 EPSON 掃描器的 IP 地址

IP 地址是掃描器在家中網絡的「門牌」，例如 `192.168.1.50`。App 靠它尋找掃描器。

1. 登入路由器，在裝置清單尋找 **DS-560** 或 **EPSON**，亦可用掃描器背面標籤的 MAC 地址核對。
2. 為它設定固定 IP（亦稱 DHCP 保留），以免地址日後改變。
3. App 會自動尋找掃描器。如找不到，才須在設定頁填寫該地址。

## 安裝

[![加入 repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. 按上方按鈕，或在「設定 > Apps > App store > 選單 > Repositories」加入本 repository 的網址。
2. 安裝 **DS-560 Scan to NAS**。Home Assistant 會在您的裝置上即時建立程式，需要一些時間。
3. 按照 App 內「說明文件」（Documentation）分頁的步驟設定。

## 限制

- 進紙器每次最多放 50 張普通紙，紙張較厚時須減少。使用 400 或 600 dpi 時，建議每次不超過 20 張。
- 卡紙或兩張紙黏在一起時，整疊文件須重新掃描。
- 頁面會保留進紙器的完整闊度，因此單據等細小文件會有較闊的白邊。
- 掃描器同一時間只能連接一個程式，請關閉所有電腦上的 Epson Scan 2。
- 維護者只用一部掃描器測試過。請先核對最初幾次的 PDF，再棄置正本。

## 私隱與保安

- 掃描檔不會離開您的網絡。App 只會連接掃描器、您的儲存空間及 Home Assistant。
- 未經處理的原始檔案會在 Home Assistant 保留 180 日，沒有加密，日數可以更改。這些檔案不會納入 Home Assistant 備份。
- 掃描器本身的網絡協定沒有密碼，也沒有加密，請將它放在您信任的網絡。
- 回報問題時，請勿上載真實文件。

## 鳴謝

本項目分支自 Stefan Bogdanski 的
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。
他的程式在本 App 內原封不動地運行，亦可脫離 Home Assistant 獨立使用，詳見 [docs/daemon.md](docs/daemon.md)。
OCR 由 [RapidOCR](https://github.com/RapidAI/RapidOCR) 及
[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) 的 PP-OCR 模型處理，
後備引擎及韓文使用 [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) 及
[Tesseract](https://github.com/tesseract-ocr/tesseract)。

以 [Apache License 2.0](LICENSE) 授權，詳見 [NOTICE](NOTICE)。本項目與 Seiko Epson 無關。

---

## English

> **Credit:** built on [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by [Stefan Bogdanski](https://github.com/bogdanskistefan).
> He worked out how the scanner talks over Wi-Fi and wrote the program that does it.
> This fork adds the Home Assistant app, OCR and page clean-up around his work.

A **Home Assistant** app for the Epson DS-560 document scanner, with settings and instructions in **Chinese and English**. Press the button on
the scanner and a searchable PDF appears on your NAS. No computer has to be on.

Epson's own software only reacts to the button over Wi-Fi while Epson Scan is
open on a computer. This app takes over that job.

### What it does

- Reacts to the scanner button over Wi-Fi
- Scans both sides and skips blank pages
- Straightens pages and turns them the right way up
- Finds the scanner and your NAS by itself
- Sidebar page with status, recent scans and every setting
- Adds searchable text (OCR) in 11 languages, all on your own device
- Holds on to scans while the NAS is off and saves them later
- Tells you in Home Assistant or on your phone when something goes wrong

### What you need

- An Epson DS-560 on Wi-Fi with a fixed IP address, see the steps below
- Home Assistant OS on a 64-bit machine (amd64 or aarch64)
- A NAS or shared folder

Other Epson models are untested.

### Before you start: connect the scanner

#### 1. Connect the scanner to Wi-Fi

Already on your home Wi-Fi? Go to part 2. A USB cable is not enough, because this app reaches the scanner over Wi-Fi.

1. On a computer with Wi-Fi, install **EpsonNet Config** from Epson's DS-560 support page.
2. Unplug the scanner's USB cable. Set the connection mode switch to **AP mode**, open the input tray and turn the scanner on.
3. Join the scanner's own Wi-Fi with the computer. Name and password are on the label on the back of the scanner.
   The computer has no internet during this step.
4. Open EpsonNet Config, select the DS-560 and press **Configuration**. Go to **Network Interface > Network > Basic (Wireless)**.
5. Set **Communication mode** to **Infrastructure**, enter your home Wi-Fi name, security type and password, and press **Transmit**.
6. Turn the scanner off, set the switch back to **Wi-Fi** and turn it on. A steady Status light means it is connected.
7. Put the computer back on your home Wi-Fi.

Your Wi-Fi must offer **2.4 GHz** and **WPA2**. Keep the scanner on the same network as Home Assistant, not on a guest network.

#### 2. Find the EPSON scanner's IP address

The IP address is where the scanner lives on your home network, for example `192.168.1.50`. The app uses it to find the scanner.

1. Sign in to your router and look for **DS-560** or **EPSON** in the device list.
   You can compare the MAC address on the label on the back of the scanner.
2. Give it a fixed IP address (also called a DHCP reservation), so that it never changes.
3. The app finds the scanner by itself. You only need this address if it does not.

### Install

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. Press the button above, or add this repository's address in
   **Settings > Apps > App store > menu > Repositories**.
2. Install **DS-560 Scan to NAS**. Home Assistant builds it on your machine, so this takes a while.
3. Follow the steps on the app's **Documentation** tab.

### Limits

- The feeder holds up to 50 sheets of plain paper, fewer if the paper is thick. At 400 or 600 dpi, scan at most about 20 sheets at a time.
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
- Untouched originals stay on the Home Assistant disk, unencrypted, for 180 days. You can change that.
  They are left out of Home Assistant backups.
- The scanner's own network protocol has no password or encryption. Keep it on a network you trust.
- Do not post real scans in bug reports.

### Credits

This is a fork of
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by Stefan Bogdanski,
who worked out how to talk to the scanner. His program runs unchanged inside this app and also works
without Home Assistant, see [docs/daemon.md](docs/daemon.md).
OCR is done by [RapidOCR](https://github.com/RapidAI/RapidOCR) with the PP-OCR models from
[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR). [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) and
[Tesseract](https://github.com/tesseract-ocr/tesseract) are the fallback and read Korean.

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
Not affiliated with Seiko Epson.

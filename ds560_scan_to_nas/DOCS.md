# DS-560 Scan to NAS

[English](#english)

按下掃描器的按鈕，可搜尋的 PDF 便會自動存入您的資料夾。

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
3. 記下該地址，稍後填入「EPSON 掃描器 IP 地址」。

## 設定 App

1. 關閉所有電腦上的 Epson Scan 2。掃描器同一時間只能連接一個程式。
2. 在「設定 > 系統 > 儲存空間 > 加入儲存空間」加入 NAS，用途選擇「分享」（Share）。
3. 在「設定」（Configuration）分頁，填寫 EPSON 掃描器的 IP 地址及 PDF 儲存位置。
   如儲存空間名為 `scans`，位置便是 `/share/scans`。
4. 選擇文件使用的語言，開啟「測試模式」，儲存後啟動 App。
5. 開啟「記錄」（Log）分頁，待出現「已連接掃描器」，再按下掃描器的按鈕。
6. 出現「已按下按鈕」後，關閉「測試模式」，儲存並重新啟動。

## 日常使用

- 文字面向下，頁頂先進紙，然後按下按鈕。
- 每次最多放 50 張普通紙，紙張較厚時須減少。超過 50 張請分批掃描，每批會存成一個 PDF。
- 使用 600 dpi 時，建議每次不超過 20 張。
- NAS 關機時仍可掃描，恢復後會自動補存。
- 即使 OCR 失敗，PDF 仍會儲存，只是無法搜尋文字。
- 卡紙或兩張紙黏在一起時，須重新掃描整疊文件。
- 請先核對最初幾次的 PDF，再棄置正本。

## 按下按鈕沒有反應

1. 查看記錄有否顯示「已連接掃描器」。
2. 確認沒有電腦正在使用 Epson Scan 2。
3. 關閉掃描器再開啟，等候 1 分鐘。

## 原始檔案

未經處理的原始檔案會保留 30 日，不會納入 Home Assistant 備份。移除本 App 時會一併刪除。

## 鳴謝

負責與掃描器通訊的程式，是 Stefan Bogdanski 編寫的 [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。

---

## English

Press the button on the scanner. A searchable PDF appears in your folder.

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
3. Note the address. You enter it as **EPSON scanner IP address**.

### Set up the app

1. Quit Epson Scan 2 on every computer. The scanner talks to one program at a time.
2. Add your NAS in **Settings > System > Storage > Add storage** with usage **Share**.
3. On the **Configuration** tab, enter the EPSON scanner's IP address and where to save PDFs.
   A storage named `scans` is `/share/scans`.
4. Choose the languages in your documents. Turn on **Test mode**, save and start the app.
5. Open the **Log** tab, wait for `Connected`, then press the scanner button.
6. When you see `Button pressed`, turn off **Test mode**, save and restart.

### Everyday use

- Load paper face down, top edge first. Then press the button.
- Load up to 50 sheets of plain paper, fewer if the paper is thick. Scan larger stacks in batches. Each batch becomes one PDF.
- At 600 dpi, scan at most about 20 sheets at a time.
- If the NAS is off, scans wait here and are saved later.
- If OCR fails, the scan is still saved, without searchable text.
- After a paper jam or two sheets stuck together, scan the whole stack again.
- Check your first scans before you throw paper away.

### If the button does nothing

1. Check that the log says `Connected`.
2. Make sure Epson Scan 2 is not open on any computer.
3. Switch the scanner off and on, then wait a minute.

### Originals

Unprocessed scans are kept for 30 days and are left out of Home Assistant backups.
Uninstalling the app deletes them.

### Credit

The program that talks to the scanner is [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by Stefan Bogdanski.

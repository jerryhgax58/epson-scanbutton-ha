# DS-560 Scan to NAS

[English](#english)

按下掃描器的按鈕，可搜尋的 PDF 便會自動存入您的資料夾。

## 設定

1. 關閉所有電腦上的 Epson Scan 2。掃描器同一時間只能連接一個程式。
2. 將掃描器背面的開關撥至 Wi-Fi，並在路由器為它設定固定 IP。
3. 在「設定 > 系統 > 儲存空間 > 加入儲存空間」加入 NAS，用途選擇「分享」（Share）。
4. 在「設定」（Configuration）分頁，填寫掃描器的 IP 地址及 PDF 儲存位置。
   如儲存空間名為 `scans`，位置便是 `/share/scans`。
5. 選擇文件使用的語言，開啟「測試模式」，儲存後啟動 App。
6. 開啟「記錄」（Log）分頁，待出現「已連接掃描器」，再按下掃描器的按鈕。
7. 出現「已按下按鈕」後，關閉「測試模式」，儲存並重新啟動。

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

### Set up

1. Quit Epson Scan 2 on every computer. The scanner talks to one program at a time.
2. Set the switch on the back of the scanner to Wi-Fi and give it a fixed IP address in your router.
3. Add your NAS in **Settings > System > Storage > Add storage** with usage **Share**.
4. On the **Configuration** tab, enter the scanner's IP address and where to save PDFs.
   A storage named `scans` is `/share/scans`.
5. Choose the languages in your documents. Turn on **Test mode**, save and start the app.
6. Open the **Log** tab, wait for `Connected`, then press the scanner button.
7. When you see `Button pressed`, turn off **Test mode**, save and restart.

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

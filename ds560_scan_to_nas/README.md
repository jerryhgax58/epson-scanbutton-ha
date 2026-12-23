# DS-560 Scan to NAS

Press the button on the scanner. A searchable PDF appears in your folder.

[中文說明喺下面](#中文說明)

## Set up

1. Quit Epson Scan 2 on every computer. The scanner talks to one program at a time.
2. Set the switch on the back of the scanner to Wi-Fi and give it a fixed IP address in your router.
3. Add your NAS in **Settings > System > Storage > Add storage** with usage **Share**.
4. On the **Configuration** tab, enter the scanner's IP address and where to save PDFs.
   A storage named `scans` is `/share/scans`.
5. Choose the languages in your documents. Turn on **Test mode**, save and start the app.
6. Open the **Log** tab, wait for `Connected`, then press the scanner button.
7. When you see `Button pressed`, turn off **Test mode**, save and restart.

## Everyday use

- Load paper face down, top edge first. Then press the button.
- If the NAS is off, scans wait here and are saved later.
- If OCR fails, the scan is still saved, without searchable text.
- After a paper jam or two sheets stuck together, scan the whole stack again.
- Check your first scans before you throw paper away.

## If the button does nothing

1. Check that the log says `Connected`.
2. Make sure Epson Scan 2 is not open on any computer.
3. Switch the scanner off and on, then wait a minute.

## Originals

Unprocessed scans are kept for 30 days and are left out of Home Assistant backups.
Uninstalling the app deletes them.

## Credit

The program that talks to the scanner is [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton) by Stefan Bogdanski.

---

## 中文說明

撳一下 scanner 個掣，可以搜尋嘅 PDF 就會自動入你嘅資料夾。

### 設定

1. 閂咗所有電腦嘅 Epson Scan 2。Scanner 同一時間只可以連一個程式。
2. Scanner 背後個掣撥去 Wi-Fi，再喺路由器幫佢設固定 IP。
3. 喺「設定 > 系統 > 儲存空間 > 加入儲存空間」加入 NAS，用途揀「分享」（Share）。
4. 喺「設定」（Configuration）分頁填 scanner 嘅 IP 同 PDF 儲存位置。
   儲存空間叫 `scans`，位置就係 `/share/scans`。
5. 揀文件用咩語言，開「測試模式」，儲存之後啟動 App。
6. 開「記錄」（Log）分頁，等到「已連接 scanner」，再撳 scanner 個掣。
7. 見到「收到撳掣」，就熄咗「測試模式」，儲存再重新啟動。

### 日常使用

- 有字嗰面向下，頂部先入，再撳掣。
- NAS 熄咗都可以 scan，恢復之後會自動補存。
- OCR 失敗都會儲存個 PDF，只係冇得搜尋文字。
- 夾紙或者兩張紙黐埋，成疊要重新 scan。
- 頭幾次要核對 PDF，先好掉正本。

### 撳掣冇反應

1. 睇記錄有冇「已連接 scanner」。
2. 確認冇電腦開住 Epson Scan 2。
3. 熄咗 scanner 再開，等 1 分鐘。

### 原檔

未處理過嘅原檔會保留 30 日，唔會放入 Home Assistant 備份。移除呢個 App 會一齊刪走。

### 鳴謝

同 scanner 通訊嘅程式，係 Stefan Bogdanski 寫嘅 [epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)。

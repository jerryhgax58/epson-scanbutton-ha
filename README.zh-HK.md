# DS-560 Scan to NAS

[English](README.md)

俾 Epson DS-560 用嘅 Home Assistant App。撳一下 scanner 個掣，可以搜尋嘅 PDF 就會自動入 NAS，唔使開電腦。

Epson 自己嘅軟件要電腦開住 Epson Scan，先收到 Wi-Fi 撳掣。呢個 App 就係代替嗰部電腦。

## 有咩功能

- 經 Wi-Fi 接收 scanner 撳掣
- 雙面 scan，自動刪走白頁
- 自動執正同轉返正方向
- OCR 支援 11 種語言，全部喺你自己部機處理
- NAS 熄咗都可以 scan，恢復之後自動補存
- 出錯會喺 Home Assistant 或者手機通知你

## 需要咩

- 一部連咗 Wi-Fi、有固定 IP 嘅 Epson DS-560
- 行 Home Assistant OS 嘅 64 位元機（amd64 或 aarch64）
- NAS 或者共享資料夾

其他 Epson 型號未試過。

## 安裝

[![加入 repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjerryhgax58%2Fepson-scanbutton-ha)

1. 撳上面個掣，或者喺「設定 > Apps > App store > 選單 > Repositories」加入呢個 repository 嘅網址。
2. 安裝 **DS-560 Scan to NAS**。Home Assistant 會喺你部機即場建立，要等一陣。
3. 喺儲存空間加入 NAS，用途揀「分享」。
4. 填 scanner 嘅 IP 同 PDF 儲存位置，例如 `/share/` 加上你改嘅儲存空間名。
5. 揀文件用咩語言，開測試模式，啟動 App。
6. 記錄出現「收到撳掣」之後，熄測試模式，再重新啟動。

放紙：有字嗰面向下，頂部先入。

## 限制

- 夾紙或者兩張紙黐埋，成疊要重新 scan。
- 單據等細紙會連埋闊邊。
- Scanner 同一時間只可以連一個程式，所以要閂咗所有電腦嘅 Epson Scan 2。
- 作者只用一部 scanner 試過。頭幾次要核對 PDF，先好掉正本。

## 私隱同安全

- Scan 唔會離開你屋企網絡。App 只會連 scanner、你嘅儲存空間同 Home Assistant。
- 未處理過嘅原檔會喺 Home Assistant 保留 30 日，冇加密，日數可以改。佢哋唔會放入 Home Assistant 備份。
- Scanner 本身嘅網絡協定冇密碼、冇加密，請放喺你信得過嘅網絡。
- 報告問題時，唔好貼真實文件。

## 鳴謝

呢個項目 fork 自 Stefan Bogdanski 嘅
[epson-scanbutton](https://github.com/bogdanskistefan/epson-scanbutton)，最難嘅 scanner 通訊部分係佢寫。
佢個程式亦可以唔經 Home Assistant 獨立使用，睇 [docs/daemon.md](docs/daemon.md)。
OCR 用 [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) 同
[Tesseract](https://github.com/tesseract-ocr/tesseract)。

用 [Apache License 2.0](LICENSE) 授權，詳情睇 [NOTICE](NOTICE)。同 Seiko Epson 冇關係。

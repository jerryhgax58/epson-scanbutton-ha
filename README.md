# DS-560 Scan to NAS

[香港中文說明](README.zh-HK.md)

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

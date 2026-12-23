# DS-560 Scan to NAS

Press the button on the scanner. A searchable PDF appears in your folder.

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

- Load paper face down, top edge first.
- If the NAS is off, scans wait here and are saved later.
- If OCR fails, the scan is still saved, without searchable text.
- After a paper jam or two sheets stuck together, scan the whole stack again.

## If the button does nothing

1. Check that the log says `Connected`.
2. Make sure Epson Scan 2 is not open on any computer.
3. Switch the scanner off and on, then wait a minute.

## Originals

Unprocessed scans are kept for 30 days and are left out of Home Assistant backups.
Uninstalling the app deletes them.

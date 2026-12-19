# Native Installer, Cross-Version Patching & Clean Repo Guide

Lessons learned from shipping real-world Windows game patches that run cleanly on any PC.

## 1. Never Ship Python / PyInstaller as the End-User Setup
- **Problem:** PyInstaller `--onefile` bundles (especially Python 3.13 + `numpy`) weigh **20–30 MB**, can crash on older Windows 10 PCs lacking updated VC++/CRT DLLs, and frequently trigger Windows Defender / SmartScreen false positives.
- **Solution:** Build a **native C# (.NET Framework 4.x WinForms)** single-file executable using the built-in compiler `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` (keep code C# 5.0 compatible).
  - Runs natively on **every Windows 10 / 11 PC** with zero Python, zero `numpy`, and zero external DLLs.
  - Embed the compressed SDF font pack (`font_pack.bin`) + all `translations/*.json` inside a single embedded resource (`patch_data.zip`). Final `.exe` is **~600–800 KB**.
  - **SmartScreen note:** Unsigned EXEs downloaded from the internet can still show Windows SmartScreen ("Unknown publisher"). Document **More info → Run anyway** clearly in the README (only a paid Code Signing certificate removes it completely).

## 2. Support Every Store, Drive & Game Version
- **Auto-detect across ALL fixed drives (`DriveInfo.GetDrives()`), not just `C:`:**
  - Xbox Game Pass (`<Drive>:\XboxGames\<Game>\Content`)
  - Steam (`libraryfolders.vdf` + default `steamapps\common\`)
  - GOG (`<Drive>:\GOG Games\`) & Epic Games manifests (`C:\ProgramData\Epic\EpicGamesLauncher\Data\Manifests\*.item`)
  - Portable / standalone folders (`<Drive>:\Games\<Game>\`, `<Drive>:\<Game>\`)
- **Always provide manual selection:** both a **Folder picker** (`FolderBrowserDialog`) and a direct **`.exe` picker** (`OpenFileDialog`).
- **Cross-version safe text patching (key-by-key):**
  - Read `EN_*` and `RU_*` **from the user's own game files**, iterate over the user's keys (NOT the translation JSON's keys).
  - **Older game version** missing DLC sheets or lines → missing sheets/keys are **safely skipped**.
  - **Newer game version** with brand-new lines → untranslated keys **fall back cleanly to English**.
- **Look up font assets BY NAME** (e.g., `russian_body`, `russian_body_fallback`, `russian_title`, `russian_title_fallback`) with PathIDs only as fallback, so patches survive PathID shifts across updates/stores.

## 3. Polished Arabic WinForms UI Rules
- **Product feel over developer feel:**
  - Replace giant black log boxes (`RichTextBox`) with a **compact dark layout**, a **flat progress bar**, a **single status line**, and a live colored path badge (`● جاهز للتثبيت` / `● غير محدد` / `● مجلد غير صالح`).
- **Keep Arabic labels pure Arabic:** avoid mixing `(Install)`, `(Uninstall)`, or `(.exe)` inside Arabic buttons/titles (causes broken BiDi ordering). Separate English game titles (`Hollow Knight: Silksong`) from the Arabic subtitle (`التعريب العربي · الإصدار 1.2`).
- **WinForms RTL alignment quirk:** with `RightToLeft = RightToLeft.Yes`, `MiddleLeft` aligns to the **visual RIGHT** and `MiddleRight` aligns to the **visual LEFT**.
- **Prevent ugly initial selection:** set `SelectionLength = 0` and focus the primary button on `Form.Shown`.
- **Mandatory visual verification:** add a `--screenshot <out.png>` flag (`form.DrawToBitmap`), capture the actual window, and inspect it with `read_file` before releasing.

## 4. Clean Open-Source Repository Standards
- Organize cleanly — no duplicate legacy installers or one-off migration scripts:
  ```text
  repo/
  ├── .gitignore
  ├── LICENSE
  ├── README.md          # Concise, human-written + setup screenshot
  ├── docs/setup.png
  ├── fonts/             # Open-source SIL OFL 1.1 font + OFL.txt
  ├── src/               # Native installer source + build.bat
  ├── tools/             # Asset/font/shaping helpers
  └── translations/      # Clean logical UTF-8 JSON sheets
  ```
- Delete broken/superseded GitHub Releases so users only see the latest working download.

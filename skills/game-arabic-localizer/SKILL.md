---
name: game-arabic-localizer
description: >-
  Locate PC games, evaluate mod-free language-slot feasibility, present tailored
  localization choices (menus, main screen, dialogues, quests, tools, lore, names,
  dialects), build zero-lag Arabic patches with SDF fonts and RTL shaping, and
  package distributable installers. Use whenever the user asks to translate,
  Arabize, or localize a PC game into Arabic.
---

# Game Arabic Localizer

Workflow for delivering clean, zero-lag Arabic localizations for PC games, preferring native asset language-slot replacement over runtime mod loaders whenever feasible.

## Workflow

### 1. Locate & Identify the Game
Run the scanner to find the game across Steam, Xbox Game Pass, GOG, and Epic Games (or inspect the user-provided folder):
```bash
python scripts/find_game.py "<Game Name>"
```
Record the install path, store platform, engine (`Unity Mono/IL2CPP`, `Unreal`, `Godot`, `RPG Maker`, etc.), build version (e.g., `MicrosoftGame.Config` for Xbox), and localization/font candidates.

### 2. Study Mod-Free Language-Slot Feasibility
Read [engine-feasibility-guide.md](./references/engine-feasibility-guide.md) and inspect:
- Where text tables live and how they are serialized/encrypted (e.g., Unity `resources.assets` TextAssets, `.locres`, `.po`/`.csv`, JSON).
- Whether an unused language slot (e.g., `RU`, `PL`, `PT`, `IT`, `KO`) has an **isolated font bundle** or font config so `EN` remains completely untouched.
- Addressables/catalog CRC checks (if applicable).

Report a concise feasibility verdict (**Mod-Free Patch**, **Hybrid**, or **Mod Required**) and list the exact discovered text categories/sheets with entry counts.

### 3. Present Customization Choices to the User
Inspect sample keys from each discovered category, then use `ask_question` to let the user choose:
1. **Localization Scope** (multi-select from what exists in this game):
   - Main Screen (`الشاشة الرئيسية`)
   - Menus & Settings (`القوائم والإعدادات`)
   - NPC Dialogues (`المحادثات`)
   - Quests & Objectives (`المهمات`)
   - Tool, Skill & Item Descriptions (`أوصاف الأدوات والعناصر`)
   - Lore, Signs & Bestiary/Journal (`الألواح والمذكرات`)
2. **Proper Names Policy:**
   - Keep headings/titles in English (`_NAME`, `_TITLE`, `_LOC`, `NAME_*`, `INV_NAME_*`) and transliterate names phonetically into Arabic inside sentences (e.g., `هورنيت`, `روزاريز`) — *(Recommended)*
   - Translate everything into Arabic
   - Keep English names inside Arabic text
3. **Adaptation & Dialect Style:**
   - Natural Arabic adaptation with **character-specific dialects** (see [dialect-and-adaptation-guide.md](./references/dialect-and-adaptation-guide.md)) — *(Recommended)*
   - Unified simple modern Arabic
4. **Rollout & Font:**
   - **Smoke Test first** (1 starting area + 1 narrow shop/tool panel) before full translation — *(Recommended)*
   - Full rollout immediately

### 4. Backup & 1-Click Restore
Before modifying any game file:
- Copy ONLY the target files to `backup/` and record SHA-256 hashes in `backup/checksums.txt`.
- Create `restore_original.bat` in the project directory.

### 5. Build Font & Arabic Text Pipeline
Read [arabic-rendering-and-fonts.md](./references/arabic-rendering-and-fonts.md):
- Use an open-source **SIL OFL 1.1** font (e.g., `Amiri-Regular.ttf` or `NotoNaskhArabic-Regular.ttf`) for anything intended for public release.
- Check the original asset's `TMP_Glyph.y` / UV coordinate orientation (`top-down` vs `bottom-up`) before packing SDF atlases.
- Generate a simulated preview image (`preview_sample_text.png`) and inspect it with `read_file` to verify glyph orientation, connections, and baseline alignment before patching game files.
- Use [arabic_shaper.py](./scripts/arabic_shaper.py) to wrap per UI box width (`~24` chars + `<align=right>` for narrow shop/tool panels, `~30` for lore/quests, `~38` for wide dialogues), shape Presentation Forms-B + Lam-Alef, and reverse each line individually while keeping tags and placeholders intact.

### 6. Smoke Test → Parallel Full Adaptation
1. Patch the Smoke Test batch first and have the user verify in-game: font clarity, narrow-box wrapping, RTL order, and 0% lag.
2. Once approved, split remaining sheets across parallel translation subagents using [dialect-and-adaptation-guide.md](./references/dialect-and-adaptation-guide.md).
3. Run automated validation across every JSON sheet before building:
   - Exact key count & key order match against extracted source
   - All game tags (`<br>`, `<page>`, `{0}`, etc.) preserved identically
   - Zero Tashkeel or pre-shaped glyphs in source `translations_ar/*.json`
   - Zero stray Latin characters in Arabic body text (if phonetic transliteration mode was chosen)

### 7. Version-Agnostic Native Installer & Clean Public Release
Read [installer-and-ui-guide.md](./references/installer-and-ui-guide.md) when packaging for sharing/GitHub:
- Never include `.assets`, `.bundle`, `.resS`, `.pak`, `*.exe`, `*.zip`, `backup/`, or `extracted_en/` in git (enforce via `.gitignore`).
- Ship a **native C# (.NET Framework 4.x WinForms)** single-file setup (`csc.exe`, ~600–800 KB) — NOT Python/PyInstaller — embedding only `font_pack.bin` (OFL 1.1) + `translations/*.json` inside `patch_data.zip`.
- Auto-detect across **all fixed drives and stores** (Steam + `libraryfolders.vdf`, Xbox Game Pass, GOG, Epic, portable copies) + provide manual **Folder** and **`.exe`** pickers.
- Patch **key-by-key** from the user's own `EN_*` / target-slot assets (safe on older & newer versions) and look up font assets **by name** with PathID fallback.
- Polish the WinForms UI (compact dark card, flat progress bar, single status line, pure Arabic RTL labels, no giant log box), inspect a real `--screenshot` PNG with `read_file`, and verify install + uninstall SHA-256 roundtrip via `--cli-test`.
- Keep the GitHub repo clean (`src/`, `tools/`, `translations/`, `fonts/`, `docs/setup.png`), remove dead scripts/legacy installers and broken old releases, and write a concise, human-sounding `README.md`.

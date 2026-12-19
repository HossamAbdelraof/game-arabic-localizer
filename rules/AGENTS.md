# Game Arabic Localization Rules

Follow these rules whenever the user asks to localize, Arabize, or build an Arabic patch for any PC game.

1. **Locate & Study Feasibility First (Mod-Free First)**
   - Before proposing runtime mod loaders (`BepInEx`, `XUnity.AutoTranslator`, `UE4SS`) or editing any file, locate the game installation (`find_game.py` or user-supplied path), identify its engine, store platform, and version, and check whether an **unused language slot** (such as `RU`, `PL`, `PT`, `IT`, `KO`) can be replaced directly inside native assets without affecting game performance or touching `EN`.

2. **Present Explicit Localization Choices to the User**
   - Inspect the game's real text sheets/categories first, then ask the user (via `ask_question`) to choose:
     - **Scope:** Main Screen (`الشاشة الرئيسية`), Menus & UI (`القوائم`), Dialogues (`المحادثات`), Quests (`المهمات`), Tool/Item/Skill Descriptions (`أوصاف الأدوات والعناصر`), Lore/Journal (`الألواح والمذكرات`).
     - **Proper Names Policy:** English titles/headings + phonetic Arabic pronunciation inside Arabic sentences (recommended for looking up guides), full Arabic, or English inside sentences.
     - **Tone & Dialects:** Natural Arabic adaptation with character-specific dialects vs unified simple Arabic (never stiff literal translation).
     - **Font & Rollout:** Open-source or user-chosen font, and whether to run a small **Smoke Test** area + narrow UI panel first (recommended) before translating the whole game.

3. **Safety, Backups & Platform Updates**
   - Always copy untouched original target files into a dedicated `backup/` folder, record SHA-256 checksums, and create a 1-click `restore_original.bat` before making any modification.
   - Never modify `EN_*` or shared English font bundles when targeting an alternate language slot.
   - For **Xbox Game Pass (`XboxGames\`)** titles, track the build version in `MicrosoftGame.Config`, re-verify backups after official updates, and advise the user to restore originals before updating via the Xbox App.

4. **Arabic Text Shaping, Wrapping & Font Verification**
   - Never inject raw unshaped UTF-8 Arabic into engines that lack native BiDi/HarfBuzz shaping.
   - Wrap text logically **per UI container width** (e.g., ~24 chars + `<align=right>` for narrow shop/tool/inventory boxes; ~38 chars for wide dialogue boxes) across multiple lines **without cutting content**, then shape (Presentation Forms-B + Lam-Alef ligatures) and reverse each wrapped line individually while preserving tags, placeholders (`{0}`, `%s`), and multi-word LTR tokens.
   - Always verify atlas glyph coordinate conventions (`top-down` vs `bottom-up`) against original game assets and inspect a rendered preview PNG (`read_file`) before deploying any font bundle.

5. **Clean Installers, Publishing & Licensing**
   - Never commit or distribute copyrighted game binaries (`.assets`, `.bundle`, `.resS`, `.pak`, `.pck`) or extracted original English game dumps.
   - Build distributable installers as **native zero-dependency Windows patchers (e.g., C# .NET Framework 4.x via `csc.exe`, NOT Python/PyInstaller)** that read the user's own legally installed files key-by-key (safe across stores, portable copies, and older/newer versions), auto-detect across all drives with manual folder/`.exe` pickers, and look up font assets by name.
   - Always use open-source **SIL OFL 1.1** fonts (such as `Amiri` or `Noto Naskh Arabic`) for public releases, keep repos clean (no legacy installers/one-off scripts), and visually inspect a screenshot of the installer UI before releasing.

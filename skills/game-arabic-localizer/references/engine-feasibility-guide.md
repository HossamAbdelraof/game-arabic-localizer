# Engine & Mod-Free Feasibility Guide

Goal: Determine whether a PC game can be localized into Arabic by replacing an unused language slot directly inside native files (**0% performance overhead, zero mod loader**) rather than injecting runtime hooks.

## 1. Engine Fingerprinting

| Indicator inside game folder | Engine / Platform | Typical Localization Storage |
|---|---|---|
| `UnityPlayer.dll` + `*_Data\Managed\` | **Unity (Mono)** | `resources.assets`, `StreamingAssets\aa\`, `Managed\*.dll` |
| `UnityPlayer.dll` + `GameAssembly.dll` | **Unity (IL2CPP)** | `resources.assets`, `StreamingAssets\aa\`, `global-metadata.dat` |
| `Engine\Binaries\` + `*.pak` / `*.utoc` | **Unreal Engine 4/5** | `Content\Localization\Game\<lang>\Game.locres` inside `.pak` |
| `*.pck` or embedded PCK + `Godot` binary | **Godot 3 / 4** | `.translation`, `.po`, `.csv` inside `.pck` |
| `www\data\MapInfos.json` or `data\MapInfos.json` | **RPG Maker MV / MZ** | Plain JSON files in `data\` + `js\plugins\` |
| `MicrosoftGame.Config` in `Content\` | **Xbox Game Pass / GDK** | Any engine above, wrapped in `C:\XboxGames\<Title>\Content\` |

## 2. Unity Mod-Free Feasibility Checklist

1. **Locate Text Tables:**
   - Inspect `*_Data\resources.assets` (ClassID `49` `TextAsset`) and `StreamingAssets\aa\` Addressables bundles.
   - Check `Managed\*Localization*.dll` (or `Assembly-CSharp.dll`) for:
     - `LocalizationSettings` / `Language` enum codes (`EN`, `RU`, `FR`, `DE`, `ES`, `IT`, `PT`, `JA`, `KO`, `ZH`).
     - Encryption wrappers (e.g., `AES-256-ECB PKCS7` + Base64 XML, XOR, or plain XML/JSON/CSV).
   - Check `StreamingAssets\aa\catalog.bin` for `UseCrc` / CRC flags. If `UseCrc` is absent/disabled on local bundles, edited bundles load without touching `catalog.bin`.

2. **Check Font Isolation (Critical for Keeping English Untouched):**
   - Look in `StreamingAssets\aa\StandaloneWindows64\` for per-language font bundles (`fonts_assets_russian.bundle`, `fonts_assets_korean.bundle`, etc.).
   - Prefer replacing a language that:
     1. Has its **own isolated font bundle** (so `fonts_assets_english.bundle` and shared menu fonts are never touched).
     2. Uses standard `TMPro.TMP_FontAsset` (`MonoBehaviour` ClassID `114`) with a `fallbackFontAssets` list and `Texture2D` Atlas (`Alpha8` in `.resS`).
   - Keep the original Latin/Cyrillic font asset intact and inject the Arabic SDF font into its **`fallbackFontAssets`** list so English menus inside that language slot still render cleanly with the game's original font.

3. **Feasibility Verdict Criteria:**
   - **Mod-Free Patch (Best):** Text assets are editable/re-serializable AND target language has an isolated font asset/bundle.
   - **Hybrid:** Text assets are editable, but fonts are shared (`fontsmenu_assets_all.bundle`) or runtime shaping is required.
   - **Mod Required:** Heavy custom archive signatures, server-verified files, or dynamic user-generated strings that cannot be pre-shaped offline.

## 3. Xbox Game Pass (`C:\XboxGames\`) Specifics

- Read `Content\MicrosoftGame.Config` `<Identity ... Version="..." />` to record the exact installed build version.
- Modifying files inside `XboxGames\` works on most GDK titles, **but official Xbox App updates will fail or overwrite partial patches** if `resources.assets` mismatches the new build (causing Unity `[Position out of bounds!]` crashes in `%LOCALAPPDATA%Low\<Studio>\<Game>\Player.log`).
- Always advise Xbox users to click **Restore Original / Uninstall** before running an official Xbox update, or run **Manage -> Files -> Verify and Repair** if an update ran mid-patch, then re-backup and re-apply the patch.

## 4. Other Engines Quick Notes

- **Unreal Engine:** `.locres` files can be unpacked/repacked from `.pak` (or loaded via a loose `~mods` `.pak` containing only `.locres` + font `.uasset`). Unreal 4.21+ has native ICU/HarfBuzz RTL when built with ICU data; otherwise pre-shape per-line offline.
- **Godot 4:** Supports native HarfBuzz + ICU RTL out of the box if `.ttf`/`.otf` Arabic font fallback is configured and `.po`/`.translation` is packed cleanly. Godot 3 requires offline shaping.
- **RPG Maker MV/MZ:** Plain `data/*.json` + adding an Arabic `.woff2`/`.ttf` in `fonts/` + CSS `@font-face`; requires offline shaping unless a BiDi plugin is added.

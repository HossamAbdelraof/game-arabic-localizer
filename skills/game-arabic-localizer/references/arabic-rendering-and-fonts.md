# Arabic Rendering, SDF Atlases & RTL Engineering Guide

## 1. Never Inject Unshaped Arabic into Non-RTL Engines
Unity TextMeshPro (older builds or builds compiled without `RTLTextMeshPro`), custom bitmap text renderers, and many game engines do not perform Arabic contextual joining or BiDi reordering.
- Raw `U+0621..U+064A` renders **disconnected and backwards**.
- Solution without runtime mods:
  1. **Wrap logically first** per UI container width (do NOT shorten content — break into multiple lines).
  2. **Shape** Arabic letters into Presentation Forms-B (`U+FE80..U+FEFC`) including all 4 **Lam-Alef ligatures** (`لآ لأ لإ لا`), stripping Tashkeel marks so connections never break.
  3. **Reverse each wrapped line individually** while keeping `{0}` placeholders, tags (`<br>`, `<page>`, `<color=...>`), and multi-word LTR runs (`[A-Za-z0-9]+(?:\s+[A-Za-z0-9]+)*`) in forward LTR order, and mirroring brackets `() [] «»`.

## 2. Container-Aware Line Wrapping
Different UI panels have different widths:
- **Narrow Shop / Item / Tool / Relic panels:** wrap at **`~24` chars** and wrap the processed Arabic output in `<align=right>...</align>` (if TMP rich text is enabled) so lines align cleanly on the right without spilling orphan words onto extra lines.
- **Medium Quest / Lore / Inspect / Journal boxes:** wrap at **`~30` chars**.
- **Wide NPC Dialogue boxes:** wrap at **`~38` chars** (stays safely inside the box margin so Unity never re-wraps a pre-reversed line!).

## 3. Generating Clean TextMeshPro SDF Atlases
1. **Font Selection & Licensing:**
   - Local personal testing can use Windows fonts, **but any public/GitHub/Nexus distribution MUST use an open-source SIL OFL 1.1 font** (e.g., `Amiri-Regular.ttf` or `NotoNaskhArabic-Regular.ttf`).
2. **Glyph Coverage Check (Critical Pitfall):**
   - Many Arabic fonts (such as `Arabic Typesetting`) rely on OpenType GSUB tables and **omit isolated Presentation Forms-B codepoints** (e.g., `U+FE8D`, `U+FE91`, etc.) from their `cmap` table!
   - Always test rendered bitmaps against `.notdef` (`U+0378`). Map any missing isolated Presentation Forms-B codepoints to render their corresponding base `U+0621..U+064A` glyph, and also alias base `U+0621..U+064A` to those atlas rectangles.
3. **4x Supersampled Euclidean SDF:**
   - Render each glyph at `4x` scale (e.g., `render_size=76` -> `304px`) with generous canvas margin.
   - Snap tight ink bbox outward to multiples of `4` so 4x4 block averaging aligns cleanly.
   - Compute `signed_dist = edt(mask) - edt(~mask) + bold_dilate_4x` (use slight positive dilation like `+1.2` for body and `+2.2` for titles so strokes stay crisp on dark game backgrounds).
   - Map `clip(128 + (signed_dist / (padding * 4)) * 127, 0, 255)` matching `FaceInfo.Padding = 5.0` and the existing TMP SDF material!
4. **Coordinate Orientation Check (CRITICAL):**
   - In Unity `.resS` raw `Alpha8` Texture2D data, rows are stored **bottom-up** (`np.flipud(atlas_topdown)`).
   - **HOWEVER**, serialized `TMP_Glyph.y` inside `TMP_FontAsset` (`MonoBehaviour`) in Unity 6 / Silksong-era TMP is stored **TOP-DOWN** (`0 = top` of the upright texture)!
   - **Always verify** by reading a sample glyph (like `'!'` or `'A'`) from the **original** game bundle's `TMP_FontAsset` against `np.flipud(orig_ress)` vs `orig_ress` before writing your builder. Getting `y` inverted makes every Arabic letter render transparent while spaces and punctuation still show!
5. **Mandatory Visual Preview:**
   - Simulate TMP rendering 2–3 Arabic sample lines (including `<br>` wrapping and numbers/tags) into `preview_sample_text.png` and inspect it visually with `read_file` before touching game files.

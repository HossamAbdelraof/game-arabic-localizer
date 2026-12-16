# Natural Arabic Adaptation & Dialect Casting Guide

## 1. Core Adaptation Principles
- **Natural Adaptation, NOT Literal Translation:** Rewrite sentences so they sound like a real Arabic speaker in that situation while keeping 100% of the original meaning. Never shorten or delete parts of lore/dialogue to fit a box — let multi-line wrapping handle box width.
- **No Heavy Classical Arabic (لا فصحى ثقيلة):** Keep vocabulary accessible, vivid, and effortless to read.
- **Unvoweled Clean Source JSON:** Store logical UTF-8 Arabic without Tashkeel (`0x064B..0x065F`, `0x0670`) or pre-shaped Presentation Forms-B (`0xFE70..0xFEFC`). Let the build-time shaper convert everything cleanly.
- **Protagonist Gender Consistency:** Confirm the protagonist's gender early (e.g., Hornet = feminine: `أنتِ` / `إنتي`, `تقدري`, `ابحثي`) and enforce it across every sheet and dialect.

## 2. Proper Names & Searchability Policy
When the user wants **English titles + phonetic Arabic inside sentences** (ideal balance of readability and wiki/guide searchability):
1. **Keep Titles & Keys in English:** Preserve keys ending in `_NAME`, `_TITLE`, `_LOC`, or starting with `NAME_`, `INV_NAME_` verbatim in English (e.g., `Rosary Necklace`, `Rune Harp`, quest names, boss names).
2. **Transliterate Names Phonetically Inside Arabic Text:** Write proper names using accurate Arabic phonetics instead of mixing Latin words inside an Arabic sentence (e.g., `هورنيت`, `فارلوم`, `سيتاديل`, `بون بوتوم`, `روزاريز`, `بيلهارت`, `ويفرز`).
3. **Attach Arabic Prefixes Cleanly:** Never leave detached `الـ روزاريز` or `بـ فارلوم` — attach `ال`, `ب`, `ل`, `ك`, `ف`, `و` directly (`الروزاريز`, `بفارلوم`).

## 3. Character Dialect Casting Matrix
Match each NPC archetype to a distinct, consistent Arabic voice:

| Character Archetype | Dialect / Register | Style Notes |
|---|---|---|
| **Pirates, Sailors, Smugglers, Thieves** | **إسكندرانية / بحراوية** | Bold, street-smart, maritime slang (`يا ريسة، البحر غدّار، صفقة على كيفك`). |
| **Elderly Pilgrims & Old Folk** | **شعبية دافئة حكيمة** | Gentle, caring, weathered (`يا بنتي، ربنا يعينك على الطريق، العمر فات`). |
| **Villagers, Smiths, Shopkeepers, Couriers** | **مصرية يومية بسيطة** | Friendly, practical, down-to-earth. |
| **Circus, Troupe, Musicians, Cheerful Travelers** | **شامية / لبنانية مرحة** | Upbeat, musical, expressive (`يا أهلاً وسهلاً، شو هالنشاط، عال العال`). |
| **Eccentric Hermits, Alchemists, Odd Scientists** | **شامية / فلكلورية غريبة الأطوار** | Quirky, dramatic, obsessive, or humorous. |
| **Nobles, Aristocrats & Palace Servants** | **عربية راقية مهذّبة** | Polished, slightly formal, still easy to read. |
| **Warriors, Knights, Rivals & Protagonist** | **عربية بيضاء حادة وقوية** | Crisp, confident, direct, zero stiff archaisms. |
| **Ancient Beings, Mystics, Spirits & Automatons** | **عربية شاعرية / غامضة مبسطة** | Atmospheric, rhythmic (or mechanical cadence for constructs). |
| **Shops, Tools, Items, Tablets, Quests, Journal** | **عربية حديثة واضحة ومباشرة** | Crystal clear gameplay clarity without slang clutter. |

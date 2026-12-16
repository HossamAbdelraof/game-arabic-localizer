"""Auto-discover installed PC games (Steam, Xbox Game Pass, GOG, Epic) and inspect engine/localization files."""

from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET


def _safe_listdir(path: str) -> list[str]:
    try:
        return os.listdir(path)
    except OSError:
        return []


def _read_steam_libraries() -> list[str]:
    libs: list[str] = []
    vdf_candidates = [
        r"C:\Program Files (x86)\Steam\steamapps\libraryfolders.vdf",
        r"C:\Program Files\Steam\steamapps\libraryfolders.vdf",
    ]
    for drive in ("C", "D", "E", "F"):
        vdf_candidates.append(rf"{drive}:\SteamLibrary\steamapps\libraryfolders.vdf")

    seen: set[str] = set()
    for vdf in vdf_candidates:
        if not os.path.isfile(vdf):
            continue
        try:
            txt = open(vdf, "r", encoding="utf-8", errors="ignore").read()
            for m in re.findall(r'"path"\s+"([^"]+)"', txt):
                p = os.path.join(m.replace("\\\\", "\\"), "steamapps", "common")
                if os.path.isdir(p) and p.lower() not in seen:
                    seen.add(p.lower())
                    libs.append(p)
        except OSError:
            pass
        common = os.path.join(os.path.dirname(vdf), "common")
        if os.path.isdir(common) and common.lower() not in seen:
            seen.add(common.lower())
            libs.append(common)
    return libs


def _discover_games() -> list[tuple[str, str, str]]:
    """Return list of (name, store, root_dir)."""
    found: list[tuple[str, str, str]] = []
    seen_dirs: set[str] = set()

    def add(name: str, store: str, path: str) -> None:
        norm = os.path.normcase(os.path.abspath(path))
        if norm not in seen_dirs and os.path.isdir(path):
            seen_dirs.add(norm)
            found.append((name, store, path))

    # 1. Xbox Game Pass / GDK
    for drive in ("C", "D", "E", "F"):
        xb = rf"{drive}:\XboxGames"
        for entry in _safe_listdir(xb):
            p = os.path.join(xb, entry)
            content = os.path.join(p, "Content")
            add(entry, "Xbox Game Pass", content if os.path.isdir(content) else p)

    # 2. Steam libraries
    for common in _read_steam_libraries():
        for entry in _safe_listdir(common):
            add(entry, "Steam", os.path.join(common, entry))

    # 3. GOG Games
    for drive in ("C", "D", "E", "F"):
        gog = rf"{drive}:\GOG Games"
        for entry in _safe_listdir(gog):
            add(entry, "GOG", os.path.join(gog, entry))

    # 4. Epic Games manifests
    epic_dir = r"C:\ProgramData\Epic\EpicGamesLauncher\Data\Manifests"
    for fn in _safe_listdir(epic_dir):
        if not fn.endswith(".item"):
            continue
        try:
            item = json.load(open(os.path.join(epic_dir, fn), encoding="utf-8", errors="ignore"))
            if item.get("InstallLocation") and item.get("DisplayName"):
                add(item["DisplayName"], "Epic Games", item["InstallLocation"])
        except (OSError, ValueError):
            pass

    return found


def _inspect_game(name: str, store: str, root: str) -> dict:
    info = {
        "name": name,
        "store": store,
        "path": root,
        "version": "",
        "engine": "Unknown",
        "unity_version": "",
        "candidates": [],
    }

    # Check Xbox version
    mgc = os.path.join(root, "MicrosoftGame.Config")
    if os.path.isfile(mgc):
        try:
            tree = ET.parse(mgc)
            ident = tree.getroot().find("Identity")
            if ident is not None:
                info["version"] = ident.attrib.get("Version", "")
                if ident.attrib.get("DefaultDisplayName"):
                    info["name"] = ident.attrib["DefaultDisplayName"]
        except (OSError, ET.ParseError):
            pass

    entries = _safe_listdir(root)
    data_dirs = [e for e in entries if e.endswith("_Data") and os.path.isdir(os.path.join(root, e))]

    if "UnityPlayer.dll" in entries or data_dirs:
        if "GameAssembly.dll" in entries:
            info["engine"] = "Unity (IL2CPP)"
        elif data_dirs and os.path.isdir(os.path.join(root, data_dirs[0], "Managed")):
            info["engine"] = "Unity (Mono)"
        else:
            info["engine"] = "Unity"

        if data_dirs:
            dd = os.path.join(root, data_dirs[0])
            ggm = os.path.join(dd, "globalgamemanagers")
            if os.path.isfile(ggm):
                try:
                    head = open(ggm, "rb").read(256)
                    m = re.search(rb"(?:20\d\d|6000)\.\d+\.\d+[a-z0-9]+", head)
                    if m:
                        info["unity_version"] = m.group(0).decode("ascii", "ignore")
                except OSError:
                    pass

            cands: list[str] = []
            for fn in ("resources.assets",):
                if os.path.isfile(os.path.join(dd, fn)):
                    cands.append(os.path.join(data_dirs[0], fn))

            managed = os.path.join(dd, "Managed")
            for fn in _safe_listdir(managed):
                if any(k in fn.lower() for k in ("local", "lang", "i2", "textmesh")):
                    cands.append(os.path.join(data_dirs[0], "Managed", fn))

            for dirpath, _, fns in os.walk(os.path.join(dd, "StreamingAssets")):
                for fn in fns:
                    if any(k in fn.lower() for k in ("font", "loc", "lang", "text", "catalog.bin")):
                        rel = os.path.relpath(os.path.join(dirpath, fn), root)
                        cands.append(rel)
                if len(cands) > 30:
                    break
            info["candidates"] = cands[:25]

    elif os.path.isdir(os.path.join(root, "Engine")) or any(e.endswith(".pak") for e in entries):
        info["engine"] = "Unreal Engine"
        paks = []
        for dirpath, _, fns in os.walk(root):
            for fn in fns:
                if fn.endswith((".pak", ".utoc", ".locres")):
                    paks.append(os.path.relpath(os.path.join(dirpath, fn), root))
            if len(paks) >= 15:
                break
        info["candidates"] = paks[:15]

    elif any(e.endswith(".pck") for e in entries):
        info["engine"] = "Godot"
        info["candidates"] = [e for e in entries if e.endswith(".pck")]

    elif os.path.isfile(os.path.join(root, "data", "MapInfos.json")) or os.path.isfile(
        os.path.join(root, "www", "data", "MapInfos.json")
    ):
        info["engine"] = "RPG Maker MV/MZ"
        info["candidates"] = ["data/ (or www/data/) JSON files"]

    return info


def main() -> None:
    query = " ".join(sys.argv[1:]).strip().lower() if len(sys.argv) > 1 else ""
    games = _discover_games()
    if query:
        matched = [g for g in games if query in g[0].lower() or query in g[2].lower()]
    else:
        matched = games

    if not matched:
        print(f"No installed games matched query={query!r} across Steam/XboxGames/GOG/Epic.")
        return

    for name, store, path in matched:
        info = _inspect_game(name, store, path)
        eng = info["engine"] + (f" {info['unity_version']}" if info["unity_version"] else "")
        ver = f" | Build: {info['version']}" if info["version"] else ""
        print(f"[{info['store']}] {info['name']}{ver}")
        print(f"  Path:   {info['path']}")
        print(f"  Engine: {eng}")
        if info["candidates"]:
            print("  Localization/Font Candidates:")
            for c in info["candidates"]:
                print(f"    - {c}")


if __name__ == "__main__":
    main()

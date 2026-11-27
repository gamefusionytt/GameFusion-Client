import os
import re
from pathlib import Path

APP_NAME = "GameFusion Client"
APP_VERSION = "7.0.0"

# Geheimer Admin-Zugang (5x auf das Logo oben links klicken oder Strg+Shift+A)
ADMIN_PASSWORD_HASH = ""
ADMIN_PASSWORD = "GameFusion2026"

# Optionaler Microsoft-Login & CurseForge-Key
AZURE_CLIENT_ID = "HIER_DEINE_AZURE_CLIENT_ID_EINTRAGEN"
REDIRECT_URL = "http://127.0.0.1:8080/callback"
CURSEFORGE_API_KEY = ""

MODRINTH_API = "https://api.modrinth.com/v2"
MOJANG_MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
HTTP_HEADERS = {"User-Agent": f"GameFusionClient/{APP_VERSION} (gamefusionyt.pages.dev)"}

FALLBACK_VERSIONS = [
    {"id": "1.21.11", "type": "release"},
    {"id": "1.21.4", "type": "release"},
    {"id": "1.21.1", "type": "release"},
    {"id": "1.20.4", "type": "release"},
    {"id": "1.20.1", "type": "release"},
    {"id": "1.19.4", "type": "release"},
    {"id": "1.18.2", "type": "release"},
    {"id": "1.16.5", "type": "release"},
    {"id": "1.12.2", "type": "release"},
    {"id": "1.8.9", "type": "release"},
]

CLIENT_MODS = [
    {"slug": "fabric-api", "name": "Fabric API", "cat": "fps", "tag": "CORE", "desc": "Basis-Bibliothek für Fabric-Mods."},
    {"slug": "sodium", "name": "Sodium", "cat": "fps", "tag": "FPS+", "desc": "Hohe FPS & schnelle Render-Engine."},
    {"slug": "lithium", "name": "Lithium", "cat": "fps", "tag": "SPEED", "desc": "Optimiert Physik & Ladezeiten."},
    {"slug": "ferrite-core", "name": "FerriteCore", "cat": "fps", "tag": "RAM", "desc": "Reduziert den RAM-Verbrauch."},
    {"slug": "immediatelyfast", "name": "ImmediatelyFast", "cat": "fps", "tag": "HUD", "desc": "Schnelleres HUD & UI-Rendering."},
    {"slug": "entityculling", "name": "Entity Culling", "cat": "fps", "tag": "FPS+", "desc": "Spart GPU-Last bei verdeckten Entities."},
    {"slug": "litematica", "name": "Litematica", "cat": "build", "tag": "BUILD", "desc": "Schematics & Bauvorlagen (inkl. MaLiLib)."},
    {"slug": "tweakeroo", "name": "Tweakeroo", "cat": "build", "tag": "BUILD", "desc": "Bauen- & Inventory-Erweiterungen."},
    {"slug": "axiom", "name": "Axiom", "cat": "build", "tag": "BUILD", "desc": "3D World-Editor & Creative-Tools."},
    {"slug": "item-scroller", "name": "Item Scroller", "cat": "build", "tag": "INV", "desc": "Schnelles Sortieren & Handeln."},
    {"slug": "iris", "name": "Iris Shaders", "cat": "pvp", "tag": "SHADER", "desc": "Shader-Unterstützung mit Sodium."},
    {"slug": "zoomify", "name": "Zoomify", "cat": "pvp", "tag": "ZOOM", "desc": "Flüssiger Zoom mit Stufen."},
    {"slug": "simple-voice-chat", "name": "Simple Voice Chat", "cat": "smp", "tag": "VOICE", "desc": "Voice Chat für Multiplayer-Server."},
    {"slug": "appleskin", "name": "AppleSkin", "cat": "pvp", "tag": "HUD", "desc": "Sättigungs-Anzeige an der Hotbar."},
    {"slug": "modmenu", "name": "Mod Menu", "cat": "fps", "tag": "UI", "desc": "Mod-Übersicht im Spiel."},
    {"slug": "no-chat-reports", "name": "No Chat Reports", "cat": "smp", "tag": "SAFE", "desc": "Chat-Schutz im Multiplayer."},
    {"slug": "flashback", "name": "Flashback", "cat": "smp", "tag": "VIDEO", "desc": "Replay-Aufnahmen für Videos & Clips."},
    {"slug": "freecam", "name": "Freecam", "cat": "build", "tag": "CAM", "desc": "Freie Kamera für Builds & Tours."},
]

MOD_PACKS = [
    {"id": "pvp", "name": "PvP-Pack", "badge": "PVP", "accent": "#ff3355", "desc": "Hohe FPS, Zoom & HUD für PvP.", "slugs": ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "entityculling", "zoomify", "appleskin", "modmenu"]},
    {"id": "smp", "name": "SMP-Pack", "badge": "SMP", "accent": "#22c55e", "desc": "Voice Chat, Zoom, Replay & Speed für SMPs.", "slugs": ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "simple-voice-chat", "zoomify", "appleskin", "modmenu"]},
    {"id": "fps", "name": "FPS & Speed", "badge": "TURBO", "accent": "#06d6f0", "desc": "Schneller Start & maximale Framerate.", "slugs": ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "entityculling", "modmenu"]},
    {"id": "building", "name": "Building-Pack", "badge": "BUILD", "accent": "#f59e0b", "desc": "Litematica, Tweakeroo, Axiom & Item Scroller.", "slugs": ["fabric-api", "sodium", "lithium", "ferrite-core", "litematica", "tweakeroo", "axiom", "item-scroller", "freecam", "modmenu"]},
    {"id": "voidsmp", "name": "VoidSMP-Pack", "badge": "VOID", "accent": "#a855f7", "desc": "Abgestimmtes Paket für VoidSMP-Sessions.", "slugs": ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "entityculling", "iris", "simple-voice-chat", "zoomify", "appleskin", "modmenu"]},
]

SERVERS = [
    {"name": "VoidSMP", "ip": "voidsmp.ipv64.net", "desc": "Multiplayer SMP • Clan & Events", "badge": "SMP"},
    {"name": "DonutSMP", "ip": "donutsmp.net", "desc": "Economy & PvP SMP", "badge": "PVP"},
    {"name": "HugoSMP", "ip": "hugosmp.de", "desc": "Community SMP", "badge": "SMP"},
    {"name": "GoofySMP", "ip": "goofysmp.de", "desc": "Survival & Action SMP", "badge": "SMP"},
]

APPDATA = Path(os.getenv("APPDATA", Path.home()))
MC_DIR = APPDATA / ".minecraft"
APP_DIR = APPDATA / "GameFusionClient"
PROFILES_DIR = APP_DIR / "profiles"
COSMETICS_DIR = APP_DIR / "cosmetics"
SKINS_DIR = APP_DIR / "skins"
MUSIC_DIR = APP_DIR / "music"
ACCOUNT_FILE = APP_DIR / "account.json"
CONFIG_FILE = APP_DIR / "config_v7.json"
VERSIONS_CACHE_FILE = APP_DIR / "mojang_versions.json"

for d in (MC_DIR, MC_DIR / "versions", APP_DIR, PROFILES_DIR, COSMETICS_DIR, SKINS_DIR, MUSIC_DIR):
    d.mkdir(parents=True, exist_ok=True)


def format_gb(num_bytes):
    gb = num_bytes / (1024 ** 3)
    if gb >= 0.05:
        return f"{gb:.2f} GB"
    return f"{num_bytes / (1024 ** 2):.1f} MB ({gb:.3f} GB)"


def format_playtime(seconds):
    mins = int(seconds // 60)
    if mins < 60:
        return f"{mins} Min."
    return f"{mins / 60.0:.1f} Std."


def safe_profile_folder_name(profile_id):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", profile_id)

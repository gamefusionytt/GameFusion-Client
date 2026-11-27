import base64
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import requests

from config import (
    ACCOUNT_FILE,
    ADMIN_PASSWORD,
    ADMIN_PASSWORD_HASH,
    APP_DIR,
    APP_NAME,
    APP_VERSION,
    AZURE_CLIENT_ID,
    CLIENT_MODS,
    CONFIG_FILE,
    COSMETICS_DIR,
    CURSEFORGE_API_KEY,
    FALLBACK_VERSIONS,
    HTTP_HEADERS,
    MC_DIR,
    MOD_PACKS,
    MODRINTH_API,
    MOJANG_MANIFEST_URL,
    PROFILES_DIR,
    REDIRECT_URL,
    SERVERS,
    SKINS_DIR,
    VERSIONS_CACHE_FILE,
    format_gb,
    format_playtime,
    safe_profile_folder_name,
)


class ClientEngine:
    def __init__(self):
        self.window = None
        self.config = self._load_config()
        self.account_data = None
        self.admin_unlocked = False
        self.is_launching = False
        self.is_fullscreen = False
        self.running_sessions = {}
        self.status_text = "Bereit zum Starten."
        self.progress = 0.0
        self.max_progress = 100
        self.logs = [f"[{APP_NAME} v{APP_VERSION}] Bereit."]
        self.notifications = [
            {"id": "n1", "title": "GameFusion Client v7.0 aktiv!", "time": "Neu", "read": False},
            {"id": "n2", "title": "Doppelklick auf ein Profil öffnet alle Mods, Welten & Logs.", "time": "Tipp", "read": False},
        ]
        self.download_lock = threading.Lock()
        self.busy_slugs = set()
        self.server_cache = {"ts": 0, "data": []}
        self.versions_cache = {"ts": 0, "data": FALLBACK_VERSIONS}
        self.size_cache = {}
        self.mod_updates_cache = {}
        self.login_active = False

        threading.Thread(target=self._restore_saved_account, daemon=True).start()
        threading.Thread(target=self._fetch_mojang_versions, daemon=True).start()

    def _default_config(self):
        return {
            "active_profile_id": "main-profile",
            "profiles": [
                {"id": "main-profile", "name": "Main", "version": "1.21.11", "loader": "fabric", "ram": 4, "fast_jvm": True, "last_played": "Noch nie", "playtime_sec": 0},
                {"id": "building-1201", "name": "Building 1.20.1", "version": "1.20.1", "loader": "fabric", "ram": 6, "fast_jvm": True, "last_played": "Noch nie", "playtime_sec": 0},
            ],
            "friends": [
                {"id": "f1", "name": "MarexianCool", "note": "VoidSMP Clan", "status": "Online • VoidSMP"},
                {"id": "f2", "name": "ItzBenix_YT", "note": "Streamer", "status": "Online"},
            ],
            "socials": {
                "discord": "https://discord.com",
                "twitch": "https://www.twitch.tv/gamefosion",
                "youtube": "https://www.youtube.com/@GameFusion",
                "github": "https://github.com",
            },
            "skins": {"active_id": "default", "items": []},
            "ui": {"skin_animation": True, "accent": "#ff3355", "bg_style": "obsidian", "custom_bg": False, "hide_on_launch": False},
            "clips": {"enabled": True, "hotkey": "F9", "length_sec": 30, "quality": "1080p 60 FPS"},
            "music": {"enabled": False, "volume": 35, "track": "cyber", "custom_file": None},
            "cosmetics": {"cape_enabled": False, "cape_name": None, "totem_enabled": False, "totem_name": None},
            "admin": {"offline_test": False, "offline_name": "GameFusion_YT"},
        }

    def _load_config(self):
        cfg = self._default_config()
        if CONFIG_FILE.exists():
            try:
                saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                for key in ("active_profile_id", "profiles", "friends"):
                    if saved.get(key):
                        cfg[key] = saved[key]
                for sec in ("socials", "skins", "ui", "clips", "music", "cosmetics", "admin"):
                    if isinstance(saved.get(sec), dict):
                        cfg[sec].update(saved[sec])
            except Exception:
                pass
        for p in cfg["profiles"]:
            p.setdefault("last_played", "Noch nie")
            p.setdefault("playtime_sec", 0)
            p.setdefault("fast_jvm", True)
        cfg["admin"]["offline_test"] = False
        return cfg

    def _save_config(self):
        try:
            CONFIG_FILE.write_text(json.dumps(self.config, indent=2), encoding="utf-8")
        except Exception:
            pass

    def get_active_profile(self):
        pid = self.config.get("active_profile_id")
        for p in self.config["profiles"]:
            if p["id"] == pid:
                return p
        return self.config["profiles"][0]

    def get_profile_by_id(self, profile_id):
        if not profile_id:
            return self.get_active_profile()
        for p in self.config["profiles"]:
            if p["id"] == profile_id:
                return p
        return self.get_active_profile()

    def get_profile_dir(self, profile=None):
        prof = profile or self.get_active_profile()
        p = PROFILES_DIR / safe_profile_folder_name(prof["id"])
        for sub in ("mods", "saves", "resourcepacks", "shaderpacks", "schematics", "screenshots", "logs"):
            (p / sub).mkdir(parents=True, exist_ok=True)
        return p

    def get_mods_dir(self, profile=None):
        return self.get_profile_dir(profile) / "mods"

    def _meta_path(self, profile=None):
        return self.get_profile_dir(profile) / "mods_meta.json"

    def _load_meta(self, profile=None):
        mp = self._meta_path(profile)
        if mp.exists():
            try:
                return json.loads(mp.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def _save_meta(self, meta, profile=None):
        self._meta_path(profile).write_text(json.dumps(meta, indent=2), encoding="utf-8")

    def _get_profile_worlds(self, profile):
        saves_dir = self.get_profile_dir(profile) / "saves"
        worlds = []
        if not saves_dir.exists():
            return worlds
        for entry in saves_dir.iterdir():
            if entry.is_dir() and (entry / "level.dat").exists():
                try:
                    mtime = (entry / "level.dat").stat().st_mtime
                except Exception:
                    mtime = entry.stat().st_mtime
                dp_dir = entry / "datapacks"
                dps = [d.name for d in dp_dir.iterdir()] if dp_dir.exists() else []
                worlds.append({"folder": entry.name, "updated": time.strftime("%d.%m.%Y %H:%M", time.localtime(mtime)), "mtime": mtime, "datapacks": dps})
        worlds.sort(key=lambda w: w["mtime"], reverse=True)
        return [{"folder": w["folder"], "updated": w["updated"], "datapacks": w["datapacks"]} for w in worlds]

    def _get_profile_stats(self, profile):
        pid = profile["id"]
        now = time.time()
        cached = self.size_cache.get(pid)
        if cached and now - cached["ts"] < 15:
            return cached["data"]
        pdir = self.get_profile_dir(profile)
        total_bytes = 0
        for root, _dirs, files in os.walk(pdir):
            for fn in files:
                try:
                    total_bytes += (Path(root) / fn).stat().st_size
                except OSError:
                    pass
        mods_dir = pdir / "mods"
        active_mods = sum(1 for x in mods_dir.iterdir() if x.is_file() and x.name.endswith(".jar")) if mods_dir.exists() else 0
        data = {"storage": format_gb(total_bytes), "active_mods": active_mods, "worlds_count": len(self._get_profile_worlds(profile))}
        self.size_cache[pid] = {"ts": now, "data": data}
        return data

    def _invalidate_size_cache(self, profile_id=None):
        if profile_id:
            self.size_cache.pop(profile_id, None)
        else:
            self.size_cache.clear()

    def get_profile_details(self, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        pdir = self.get_profile_dir(prof)
        updates = self.mod_updates_cache.get(prof["id"], {})

        mods = []
        for p in sorted((pdir / "mods").iterdir(), key=lambda x: x.name.lower()):
            if p.is_file() and (p.name.endswith(".jar") or p.name.endswith(".jar.disabled")):
                upd = updates.get(p.name)
                mods.append({"filename": p.name, "display": p.name.replace(".jar.disabled", "").replace(".jar", ""), "enabled": p.name.endswith(".jar"), "size": format_gb(p.stat().st_size), "has_update": bool(upd), "update_info": upd})

        resourcepacks = [{"name": p.name, "type": "Ordner" if p.is_dir() else "ZIP"} for p in sorted((pdir / "resourcepacks").iterdir(), key=lambda x: x.name.lower()) if not p.name.startswith(".")]
        shaderpacks = [{"name": p.name, "size": format_gb(p.stat().st_size) if p.is_file() else "Ordner"} for p in sorted((pdir / "shaderpacks").iterdir(), key=lambda x: x.name.lower()) if not p.name.startswith(".")]
        worlds = self._get_profile_worlds(prof)
        datapacks = [{"world": w["folder"], "name": dp} for w in worlds for dp in w["datapacks"]]

        ss_dir = pdir / "screenshots"
        screenshots = [{"name": x.name} for x in sorted([i for i in ss_dir.iterdir() if i.is_file() and i.suffix.lower() in (".png", ".jpg", ".jpeg")], key=lambda i: i.stat().st_mtime, reverse=True)[:24]] if ss_dir.exists() else []

        logs_dir = pdir / "logs"
        latest_log_text = "Noch keine Log-Datei vorhanden."
        if (logs_dir / "latest.log").exists():
            try:
                latest_log_text = "\n".join((logs_dir / "latest.log").read_text(encoding="utf-8", errors="replace").splitlines()[-100:])
            except Exception:
                pass

        return {"ok": True, "profile": prof, "mods": mods, "client_mods": self._catalog_status(prof), "resourcepacks": resourcepacks, "shaderpacks": shaderpacks, "worlds": worlds, "datapacks": datapacks, "screenshots": screenshots, "latest_log": latest_log_text}

    def check_mod_updates(self, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        jar_files = [p for p in mods_dir.iterdir() if p.is_file() and (p.name.endswith(".jar") or p.name.endswith(".jar.disabled"))]
        if not jar_files:
            return {"ok": True, "updates": 0, "message": "Keine Mods vorhanden."}
        hashes = {hashlib.sha1(jf.read_bytes()).hexdigest(): jf.name for jf in jar_files}
        try:
            r = requests.post(f"{MODRINTH_API}/version_files/update", json={"hashes": list(hashes.keys()), "algorithm": "sha1", "loaders": [self._effective_loader(prof)], "game_versions": [prof["version"]]}, headers=HTTP_HEADERS, timeout=18)
            r.raise_for_status()
            found = {}
            for old_h, new_v in r.json().items():
                fname = hashes.get(old_h)
                files = new_v.get("files") or []
                primary = next((f for f in files if f.get("primary")), files[0] if files else None)
                if fname and primary and primary.get("filename") != fname.replace(".disabled", ""):
                    found[fname] = {"version_number": new_v.get("version_number", "Neu"), "url": primary["url"], "new_filename": primary["filename"]}
            self.mod_updates_cache[prof["id"]] = found
            return {"ok": True, "updates": len(found), "message": f"{len(found)} Update(s) gefunden." if found else "Alle Mods sind aktuell!"}
        except Exception as exc:
            return {"ok": False, "message": f"Update-Check Fehler: {exc}"}

    def apply_mod_updates(self, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        found = self.mod_updates_cache.get(prof["id"], {})
        updated = 0
        for old_name, info in list(found.items()):
            try:
                old_path = mods_dir / old_name
                was_dis = old_name.endswith(".disabled")
                dl = requests.get(info["url"], headers=HTTP_HEADERS, timeout=45)
                dl.raise_for_status()
                new_name = info["new_filename"] + (".disabled" if was_dis else "")
                tmp = mods_dir / f".{new_name}.{uuid.uuid4().hex[:6]}.tmp"
                tmp.write_bytes(dl.content)
                os.replace(tmp, mods_dir / new_name)
                if old_path.exists() and old_path.name != new_name:
                    old_path.unlink(missing_ok=True)
                updated += 1
            except Exception:
                pass
        self.mod_updates_cache[prof["id"]] = {}
        self._invalidate_size_cache(prof["id"])
        return {"ok": True, "message": f"{updated} Mod(s) aktualisiert!"}

    def select_profile(self, profile_id):
        for p in self.config["profiles"]:
            if p["id"] == profile_id:
                self.config["active_profile_id"] = profile_id
                self._save_config()
                self._sync_cosmetics_pack(p)
                return {"ok": True, "message": f"Profil '{p['name']}' aktiv!"}
        return {"ok": False, "message": "Profil nicht gefunden."}

    def save_profile(self, data):
        name = (data.get("name") or "").strip()[:36]
        if not name:
            return {"ok": False, "message": "Bitte Profilnamen eingeben."}
        version = (data.get("version") or "1.21.11").strip()
        loader = (data.get("loader") or "fabric").lower()
        if loader not in ("fabric", "vanilla", "forge", "neoforge", "quilt"):
            loader = "fabric"
        ram = max(2, min(16, int(data.get("ram", 4))))
        pid = (data.get("id") or "").strip()
        if pid:
            for p in self.config["profiles"]:
                if p["id"] == pid:
                    p.update({"name": name, "version": version, "loader": loader, "ram": ram})
                    self._save_config()
                    self._invalidate_size_cache(pid)
                    return {"ok": True, "message": f"Profil '{name}' gespeichert!"}
        new_id = f"prof-{uuid.uuid4().hex[:8]}"
        new_prof = {"id": new_id, "name": name, "version": version, "loader": loader, "ram": ram, "fast_jvm": True, "last_played": "Noch nie", "playtime_sec": 0}
        self.config["profiles"].append(new_prof)
        self.config["active_profile_id"] = new_id
        self._save_config()
        self.get_profile_dir(new_prof)
        self._sync_cosmetics_pack(new_prof)
        return {"ok": True, "message": f"Profil '{name}' erstellt!"}

    def delete_profile(self, profile_id):
        if len(self.config["profiles"]) <= 1:
            return {"ok": False, "message": "Mindestens ein Profil muss bleiben."}
        self.config["profiles"] = [p for p in self.config["profiles"] if p["id"] != profile_id]
        if self.config["active_profile_id"] == profile_id:
            self.config["active_profile_id"] = self.config["profiles"][0]["id"]
        self._save_config()
        return {"ok": True, "message": "Profil gelöscht."}

    def add_friend(self, name):
        clean = (name or "").strip()[:24]
        if not clean:
            return {"ok": False, "message": "Bitte Namen eingeben."}
        if any(f["name"].lower() == clean.lower() for f in self.config["friends"]):
            return {"ok": False, "message": "Bereits in Freundesliste."}
        self.config["friends"].append({"id": f"fr-{uuid.uuid4().hex[:6]}", "name": clean, "status": "Online"})
        self._save_config()
        self.notifications.insert(0, {"id": uuid.uuid4().hex[:6], "title": f"Freund hinzugefügt: {clean}", "time": "Jetzt", "read": False})
        return {"ok": True, "message": f"{clean} geaddet!"}

    def remove_friend(self, friend_id):
        self.config["friends"] = [f for f in self.config["friends"] if f["id"] != friend_id]
        self._save_config()
        return {"ok": True}

    def save_socials(self, data):
        for k in ("discord", "twitch", "youtube", "github"):
            if k in data:
                self.config["socials"][k] = (data[k] or "").strip()
        self._save_config()
        return {"ok": True, "message": "Soziale Konten gespeichert!"}

    def _decode_data_url(self, url):
        return base64.b64decode(url.split(",", 1)[1] if "," in url else url)

    def upload_skin(self, data_url, name):
        try:
            sid = f"skin-{uuid.uuid4().hex[:6]}"
            (SKINS_DIR / f"{sid}.png").write_bytes(self._decode_data_url(data_url))
            self.config["skins"]["items"].append({"id": sid, "name": (name or "Skin").replace(".png", "")[:26]})
            self.config["skins"]["active_id"] = sid
            self._save_config()
            return {"ok": True, "message": "Skin gespeichert & aktiviert!"}
        except Exception as exc:
            return {"ok": False, "message": f"Fehler: {exc}"}

    def select_skin(self, skin_id):
        self.config["skins"]["active_id"] = skin_id
        self._save_config()
        return {"ok": True}

    def delete_skin(self, skin_id):
        (SKINS_DIR / f"{skin_id}.png").unlink(missing_ok=True)
        self.config["skins"]["items"] = [s for s in self.config["skins"]["items"] if s["id"] != skin_id]
        if self.config["skins"]["active_id"] == skin_id:
            self.config["skins"]["active_id"] = "default"
        self._save_config()
        return {"ok": True}

    def _fetch_mojang_versions(self):
        if VERSIONS_CACHE_FILE.exists():
            try:
                cached = json.loads(VERSIONS_CACHE_FILE.read_text(encoding="utf-8"))
                if cached:
                    self.versions_cache["data"] = cached
            except Exception:
                pass
        try:
            r = requests.get(MOJANG_MANIFEST_URL, headers=HTTP_HEADERS, timeout=12)
            if r.ok:
                clean = [{"id": v["id"], "type": v.get("type", "release")} for v in r.json().get("versions", [])]
                if clean:
                    self.versions_cache = {"ts": time.time(), "data": clean}
                    VERSIONS_CACHE_FILE.write_text(json.dumps(clean), encoding="utf-8")
        except Exception:
            pass

    def get_all_versions(self):
        if time.time() - self.versions_cache["ts"] > 1800:
            threading.Thread(target=self._fetch_mojang_versions, daemon=True).start()
        return {"ok": True, "versions": self.versions_cache["data"]}

    def log(self, msg):
        self.logs.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        self.logs = self.logs[-160:]

    def set_status(self, text, progress=None):
        self.status_text = str(text)
        if progress is not None:
            self.progress = max(0.0, min(1.0, float(progress)))

    def _effective_loader(self, profile):
        ldr = profile.get("loader", "fabric").lower()
        return "fabric" if ldr == "vanilla" else ldr

    def _catalog_status(self, profile):
        mods_dir = self.get_mods_dir(profile)
        meta = self._load_meta(profile)
        all_lower = {p.name.lower(): p.name for p in mods_dir.iterdir() if p.is_file()}
        res = []
        for item in CLIENT_MODS:
            slug = item["slug"]
            tracked = meta.get(slug, {}).get("files", [])
            enabled = any((mods_dir / f).exists() for f in tracked)
            installed = enabled or any((mods_dir / f"{f}.disabled").exists() for f in tracked)
            if not installed:
                key = slug.replace("-", "")
                for low in all_lower:
                    if key in low.replace("-", "").replace("_", "") and (low.endswith(".jar") or low.endswith(".jar.disabled")):
                        installed = True
                        enabled = low.endswith(".jar")
                        break
            res.append({**item, "installed": installed, "enabled": enabled, "busy": slug in self.busy_slugs})
        return res

    def get_state(self):
        prof = self.get_active_profile()
        offline_active = self.admin_unlocked and bool(self.config["admin"].get("offline_test"))
        user = self.account_data["name"] if (self.account_data and not offline_active) else (self.config["admin"].get("offline_name") or "GameFusion_YT")
        enriched = []
        for p in self.config["profiles"]:
            st = self._get_profile_stats(p)
            enriched.append({**p, "storage": st["storage"], "active_mods": st["active_mods"], "worlds_count": st["worlds_count"], "playtime_label": format_playtime(p.get("playtime_sec", 0))})
        active_en = next((p for p in enriched if p["id"] == prof["id"]), enriched[0])
        return {
            "app_name": APP_NAME, "app_version": APP_VERSION,
            "active_profile": active_en, "profiles": enriched,
            "worlds": self._get_profile_worlds(prof),
            "running_sessions": list(self.running_sessions.values()),
            "friends": self.config["friends"], "socials": self.config["socials"], "skins": self.config["skins"],
            "notifications": self.notifications, "unread_notifications": sum(1 for n in self.notifications if not n.get("read")),
            "ui": self.config["ui"], "clips": self.config["clips"], "music": self.config["music"],
            "cosmetics": {**self.config["cosmetics"], "has_cape": (COSMETICS_DIR / "cape.png").exists(), "has_totem": (COSMETICS_DIR / "totem.png").exists()},
            "admin": {"unlocked": self.admin_unlocked, "offline_test": offline_active, "offline_name": self.config["admin"].get("offline_name", "GameFusion_YT")},
            "account": {"logged_in": self.account_data is not None, "name": self.account_data["name"] if self.account_data else None, "display_name": user, "login_active": self.login_active},
            "status": self.status_text, "progress": self.progress, "is_launching": self.is_launching,
            "active_mods_count": active_en["active_mods"], "catalog": self._catalog_status(prof), "packs": MOD_PACKS, "logs": self.logs[-90:],
        }

    def _download_modrinth_project(self, project_id, mc_ver, loader, mods_dir, visited=None, is_root=True):
        if visited is None:
            visited = set()
        if project_id in visited:
            return [], []
        visited.add(project_id)
        r = requests.get(f"{MODRINTH_API}/project/{project_id}/version", params={"loaders": json.dumps([loader]), "game_versions": json.dumps([mc_ver])}, headers=HTTP_HEADERS, timeout=15)
        r.raise_for_status()
        versions = r.json()
        if not versions:
            return [], []
        ver_obj = versions[0]
        files = ver_obj.get("files", [])
        if not files:
            return [], []
        primary = next((f for f in files if f.get("primary")), files[0])
        fname = primary["filename"]
        dest, dis = mods_dir / fname, mods_dir / f"{fname}.disabled"
        with self.download_lock:
            if dis.exists() and not dest.exists():
                dis.rename(dest)
            elif not dest.exists():
                dl = requests.get(primary["url"], headers=HTTP_HEADERS, timeout=45)
                dl.raise_for_status()
                tmp = mods_dir / f".{fname}.{uuid.uuid4().hex[:6]}.tmp"
                tmp.write_bytes(dl.content)
                os.replace(tmp, dest)
        root_files = [fname] if is_root else []
        dep_files = [] if is_root else [fname]
        for dep in ver_obj.get("dependencies", []):
            if dep.get("dependency_type") == "required" and dep.get("project_id"):
                rf, df = self._download_modrinth_project(dep["project_id"], mc_ver, loader, mods_dir, visited=visited, is_root=False)
                dep_files.extend(rf + df)
        return root_files, dep_files

    def toggle_catalog_mod(self, slug, target_enabled, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        meta = self._load_meta(prof)
        entry = meta.get(slug, {"files": [], "deps": []})
        if slug in self.busy_slugs:
            return {"ok": False, "message": "Läuft bereits..."}
        self.busy_slugs.add(slug)
        try:
            if not target_enabled:
                for f in entry.get("files", []):
                    p = mods_dir / f
                    if p.exists():
                        p.rename(mods_dir / f"{f}.disabled")
                key = slug.replace("-", "")
                for p in list(mods_dir.iterdir()):
                    if p.is_file() and p.name.endswith(".jar") and key in p.name.lower().replace("-", "").replace("_", ""):
                        p.rename(mods_dir / f"{p.name}.disabled")
                self._invalidate_size_cache(prof["id"])
                return {"ok": True, "message": f"{slug} aus."}
            for f in entry.get("files", []) + entry.get("deps", []):
                p_en, p_dis = mods_dir / f, mods_dir / f"{f}.disabled"
                if p_dis.exists() and not p_en.exists():
                    p_dis.rename(p_en)
            if any((mods_dir / f).exists() for f in entry.get("files", [])):
                self._invalidate_size_cache(prof["id"])
                return {"ok": True, "message": f"{slug} an!"}
            rf, df = self._download_modrinth_project(slug, prof["version"], self._effective_loader(prof), mods_dir)
            if not rf:
                return {"ok": False, "message": f"{slug} nicht für {prof['version']} verfügbar."}
            meta[slug] = {"files": sorted(set(rf)), "deps": sorted(set(df))}
            self._save_meta(meta, prof)
            self._invalidate_size_cache(prof["id"])
            return {"ok": True, "message": f"{slug} installiert!"}
        except Exception as exc:
            return {"ok": False, "message": f"Fehler: {exc}"}
        finally:
            self.busy_slugs.discard(slug)

    def apply_mod_pack(self, pack_id, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        if pack_id == "clear":
            for p in list(mods_dir.iterdir()):
                if p.is_file() and p.name.endswith(".jar"):
                    p.rename(mods_dir / f"{p.name}.disabled")
            self._invalidate_size_cache(prof["id"])
            return {"ok": True, "message": "Alle Mods deaktiviert."}
        pack = next((pk for pk in MOD_PACKS if pk["id"] == pack_id), None)
        if not pack:
            return {"ok": False, "message": "Paket fehlt."}
        ok_c = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for r in pool.map(lambda s: self.toggle_catalog_mod(s, True, prof["id"]), pack["slugs"]):
                if r.get("ok"):
                    ok_c += 1
        self._invalidate_size_cache(prof["id"])
        return {"ok": True, "message": f"{pack['name']}: {ok_c}/{len(pack['slugs'])} Mods aktiv!"}

    def search_store(self, query, source="modrinth", profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        ver, loader = prof["version"], self._effective_loader(prof)
        if source == "curseforge":
            cf_map = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6}
            base = "https://api.curseforge.com/v1" if CURSEFORGE_API_KEY.strip() else "https://api.curse.tools/v1/cf"
            headers = {**HTTP_HEADERS, "x-api-key": CURSEFORGE_API_KEY.strip()} if CURSEFORGE_API_KEY.strip() else HTTP_HEADERS
            try:
                r = requests.get(f"{base}/mods/search", params={"gameId": 432, "classId": 6, "searchFilter": query.strip(), "gameVersion": ver, "modLoaderType": cf_map.get(loader, 4), "sortField": 2, "sortOrder": "desc", "pageSize": 15}, headers=headers, timeout=14)
                r.raise_for_status()
                return {"ok": True, "hits": [{"id": str(m["id"]), "title": m.get("name", "Mod"), "desc": m.get("summary", ""), "source": "curseforge", "web_url": (m.get("links") or {}).get("websiteUrl", "")} for m in r.json().get("data", [])]}
            except Exception as exc:
                return {"ok": False, "hits": [], "message": f"CurseForge Fehler: {exc}"}
        r = requests.get(f"{MODRINTH_API}/search", params={"query": query.strip(), "facets": json.dumps([["project_type:mod"], [f"categories:{loader}"], [f"versions:{ver}"]]), "limit": 15}, headers=HTTP_HEADERS, timeout=14)
        r.raise_for_status()
        return {"ok": True, "hits": [{"id": h["project_id"], "title": h["title"], "desc": h.get("description", ""), "source": "modrinth", "web_url": ""} for h in r.json().get("hits", [])]}

    def install_store_mod(self, project_id, title, source="modrinth", web_url="", profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        try:
            rf, df = self._download_modrinth_project(project_id, prof["version"], self._effective_loader(prof), mods_dir)
            if not rf:
                return {"ok": False, "message": "Nicht für diese Version verfügbar."}
            meta = self._load_meta(prof)
            meta[project_id] = {"files": sorted(set(rf)), "deps": sorted(set(df))}
            self._save_meta(meta, prof)
            self._invalidate_size_cache(prof["id"])
            return {"ok": True, "message": f"{title} installiert!"}
        except Exception as exc:
            return {"ok": False, "message": f"Fehler: {exc}"}

    def toggle_file(self, filename, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        p = self.get_mods_dir(prof) / filename
        if p.exists():
            p.rename(p.with_name(p.name + ".disabled") if p.name.endswith(".jar") else p.with_name(p.name[:-len(".disabled")]))
            self._invalidate_size_cache(prof["id"])
        return {"ok": True}

    def delete_file(self, filename, profile_id=None):
        prof = self.get_profile_by_id(profile_id)
        (self.get_mods_dir(prof) / filename).unlink(missing_ok=True)
        self._invalidate_size_cache(prof["id"])
        return {"ok": True}

    def import_jar_files(self, profile_id=None):
        if not self.window:
            return {"ok": False}
        dt = getattr(getattr(webview, "FileDialog", webview), "OPEN", getattr(webview, "OPEN_DIALOG", 10))
        paths = self.window.create_file_dialog(dt, allow_multiple=True, file_types=("Minecraft Mods (*.jar)",))
        if not paths:
            return {"ok": True, "message": "Abgebrochen."}
        prof = self.get_profile_by_id(profile_id)
        mods_dir = self.get_mods_dir(prof)
        c = 0
        for s in paths:
            sp = Path(s)
            if sp.exists() and sp.suffix.lower() == ".jar":
                shutil.copy2(sp, mods_dir / sp.name)
                c += 1
        self._invalidate_size_cache(prof["id"])
        return {"ok": True, "message": f"{c} Mod(s) hinzugefügt!"}

    def save_cosmetic(self, kind, data_url, name=""):
        (COSMETICS_DIR / f"{kind}.png").write_bytes(self._decode_data_url(data_url))
        self.config["cosmetics"][f"{kind}_enabled"] = True
        self._save_config()
        self._sync_cosmetics_pack()
        return {"ok": True, "message": f"{kind.capitalize()} gespeichert & aktiviert!"}

    def toggle_cosmetic(self, kind, enabled):
        self.config["cosmetics"][f"{kind}_enabled"] = bool(enabled)
        self._save_config()
        self._sync_cosmetics_pack()
        return {"ok": True}

    def _sync_cosmetics_pack(self, profile=None):
        prof = profile or self.get_active_profile()
        pdir = self.get_profile_dir(prof)
        pack_dir = pdir / "resourcepacks" / "GameFusion-Cosmetics"
        cape_on = bool(self.config["cosmetics"].get("cape_enabled")) and (COSMETICS_DIR / "cape.png").exists()
        totem_on = bool(self.config["cosmetics"].get("totem_enabled")) and (COSMETICS_DIR / "totem.png").exists()
        shutil.rmtree(pack_dir, ignore_errors=True)
        if not cape_on and not totem_on:
            return
        pack_dir.mkdir(parents=True, exist_ok=True)
        (pack_dir / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 34, "supported_formats": [15, 99], "min_format": 15, "max_format": 99, "description": "GameFusion Cosmetics"}}, indent=2), encoding="utf-8")
        if totem_on:
            td = pack_dir / "assets/minecraft/textures/item"
            td.mkdir(parents=True, exist_ok=True)
            shutil.copy2(COSMETICS_DIR / "totem.png", td / "totem_of_undying.png")
        if cape_on:
            for rel in ("assets/minecraft/textures/entity/elytra.png", "assets/minecraft/textures/entity/equipment/wings/elytra.png"):
                dd = pack_dir / rel
                dd.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(COSMETICS_DIR / "cape.png", dd)

    def update_ui(self, data):
        self.config["ui"].update(data)
        self._save_config()
        return {"ok": True}

    def upload_bg(self, data_url):
        (APP_DIR / "custom_bg.png").write_bytes(self._decode_data_url(data_url))
        self.config["ui"].update({"custom_bg": True, "bg_style": "custom"})
        self._save_config()
        return {"ok": True, "message": "Hintergrund gespeichert!"}

    def update_clips(self, data):
        self.config["clips"].update(data)
        self._save_config()
        return {"ok": True, "message": "Clip-Settings gespeichert!"}

    def update_music(self, data):
        self.config["music"].update(data)
        self._save_config()
        return {"ok": True}

    def unlock_admin(self, pw):
        p = (pw or "").strip()
        ok = (hashlib.sha256(p.encode()).hexdigest() == ADMIN_PASSWORD_HASH.strip().lower()) if ADMIN_PASSWORD_HASH.strip() else (p == ADMIN_PASSWORD)
        if ok:
            self.admin_unlocked = True
            return {"ok": True, "message": "Admin-Modus entsperrt!"}
        return {"ok": False, "message": "Falsches Passwort."}

    def update_admin(self, data):
        if not self.admin_unlocked:
            return {"ok": False}
        self.config["admin"].update(data)
        self._save_config()
        return {"ok": True, "message": "Gespeichert."}

    def get_servers(self):
        if time.time() - self.server_cache["ts"] < 45 and self.server_cache["data"]:
            return {"ok": True, "servers": self.server_cache["data"]}
        def ping(s):
            out = {**s, "online": False, "players": 0, "max": 0}
            try:
                r = requests.get(f"https://api.mcsrvstat.us/3/{s['ip']}", headers=HTTP_HEADERS, timeout=5)
                if r.ok:
                    d = r.json()
                    out["online"] = bool(d.get("online"))
                    out["players"] = int((d.get("players") or {}).get("online", 0))
                    out["max"] = int((d.get("players") or {}).get("max", 0))
            except Exception:
                pass
            return out
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            self.server_cache = {"ts": time.time(), "data": list(pool.map(ping, SERVERS))}
        return {"ok": True, "servers": self.server_cache["data"]}

    def _restore_saved_account(self):
        if not ACCOUNT_FILE.exists() or AZURE_CLIENT_ID.startswith("HIER_"):
            return
        try:
            saved = json.loads(ACCOUNT_FILE.read_text(encoding="utf-8"))
            if saved.get("refresh_token"):
                import minecraft_launcher_lib as mclib
                self.account_data = mclib.microsoft_account.complete_refresh(AZURE_CLIENT_ID, None, REDIRECT_URL, saved["refresh_token"])
        except Exception:
            pass

    def logout(self):
        self.account_data = None
        ACCOUNT_FILE.unlink(missing_ok=True)
        return {"ok": True, "message": "Ausgeloggt."}

    def login(self):
        if AZURE_CLIENT_ID.startswith("HIER_"):
            return {"ok": False, "message": "Azure Client-ID in config.py eintragen."}
        if self.login_active:
            return {"ok": False, "message": "Login läuft bereits."}
        self.login_active = True
        threading.Thread(target=self._login_worker, daemon=True).start()
        return {"ok": True, "message": "Browser geöffnet..."}

    def _login_worker(self):
        srv = None
        try:
            import minecraft_launcher_lib as mclib
            url, state, verifier = mclib.microsoft_account.get_secure_login_data(AZURE_CLIENT_ID, REDIRECT_URL)
            got = {"u": None}
            class H(BaseHTTPRequestHandler):
                def do_GET(self):
                    if self.path.startswith("/callback"):
                        got["u"] = f"http://127.0.0.1:8080{self.path}"
                        self.send_response(200); self.end_headers(); self.wfile.write(b"Login OK")
                def log_message(self, *a): pass
            srv = HTTPServer(("127.0.0.1", 8080), H); srv.timeout = 2
            webbrowser.open(url)
            end = time.time() + 180
            while not got["u"] and time.time() < end:
                srv.handle_request()
            if got["u"]:
                code = mclib.microsoft_account.parse_auth_code_url(got["u"], state)
                self.account_data = mclib.microsoft_account.complete_login(AZURE_CLIENT_ID, None, REDIRECT_URL, code, verifier)
                ACCOUNT_FILE.write_text(json.dumps(self.account_data, indent=2), encoding="utf-8")
        finally:
            if srv: srv.server_close()
            self.login_active = False

    def start_launch(self, mode="normal", server_ip=None, world_name=None, profile_id=None):
        if self.is_launching:
            return {"ok": False, "message": "Startet bereits..."}
        prof = self.get_profile_by_id(profile_id)
        if profile_id and prof["id"] != self.config.get("active_profile_id"):
            self.config["active_profile_id"] = prof["id"]
            self._save_config()
        offline_ok = self.admin_unlocked and bool(self.config["admin"].get("offline_test"))
        if not self.account_data and not offline_ok:
            return {"ok": False, "message": "Bitte oben rechts mit Microsoft anmelden!"}
        worlds = self._get_profile_worlds(prof)
        target_world = world_name if (mode == "singleplayer" and world_name and world_name != "__menu__") else (worlds[0]["folder"] if (mode == "singleplayer" and worlds) else None)
        self.is_launching = True; self.progress = 0.1
        threading.Thread(target=self._launch_worker, args=(prof, mode, server_ip, target_world, offline_ok), daemon=True).start()
        return {"ok": True, "message": f"Starte '{prof['name']}'..."}

    def _launch_worker(self, prof, mode, server_ip, target_world, offline_ok):
        try:
            import minecraft_launcher_lib as mclib
            mc_ver, loader, ram = prof["version"], prof.get("loader", "fabric").lower(), int(prof.get("ram", 4))
            pdir = self.get_profile_dir(prof)
            self._sync_cosmetics_pack(prof)
            cb = {"setStatus": lambda t: self.set_status(t), "setProgress": lambda v: self.set_status(self.status_text, v / max(1, self.max_progress)), "setMax": lambda v: setattr(self, "max_progress", max(1, v))}
            installed = [v["id"] for v in mclib.utils.get_installed_versions(str(MC_DIR))]
            if loader == "vanilla":
                if mc_ver not in installed:
                    mclib.install.install_minecraft_version(mc_ver, str(MC_DIR), callback=cb)
                target_ver = mc_ver
            else:
                matches = [vid for vid in installed if vid.startswith("fabric-loader-") and vid.endswith(f"-{mc_ver}")] if loader == "fabric" else []
                if matches:
                    target_ver = sorted(matches)[-1]
                else:
                    self.set_status(f"Installiere Fabric {mc_ver}...", 0.25)
                    mclib.fabric.install_fabric(mc_ver, str(MC_DIR), callback=cb)
                    target_ver = sorted([v["id"] for v in mclib.utils.get_installed_versions(str(MC_DIR)) if v["id"].startswith("fabric-loader-") and v["id"].endswith(f"-{mc_ver}")])[-1]

            if self.account_data and not offline_ok:
                user, uid, tok = self.account_data["name"], self.account_data["id"], self.account_data["access_token"]
            else:
                user = (self.config["admin"].get("offline_name") or "GameFusion_YT").strip()
                uid, tok = str(uuid.uuid3(uuid.NAMESPACE_DNS, user)), "0"

            opts = {"username": user, "uuid": uid, "token": tok, "launcherName": APP_NAME, "launcherVersion": APP_VERSION, "gameDirectory": str(pdir), "jvmArguments": [f"-Xmx{ram}G", f"-Xms{min(ram,2)}G", "-XX:+UseG1GC"]}
            if mode == "singleplayer" and target_world:
                opts["quickPlaySingleplayer"] = target_world
            elif server_ip and not offline_ok:
                opts["quickPlayMultiplayer"] = server_ip

            cmd = mclib.command.get_minecraft_command(target_ver, str(MC_DIR), opts)
            if "--gameDir" in cmd:
                idx = cmd.index("--gameDir")
                if idx + 1 < len(cmd):
                    cmd[idx + 1] = str(pdir)

            for p in self.config["profiles"]:
                if p["id"] == prof["id"]:
                    p["last_played"] = time.strftime("%d.%m.%Y %H:%M")
            self._save_config()

            proc = subprocess.Popen(cmd, cwd=str(pdir), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            self.running_sessions[proc.pid] = f"{prof['name']} ({mc_ver})"
            self.set_status(f"Im Spiel: {prof['name']}", 1.0)
            if self.config["ui"].get("hide_on_launch") and self.window:
                self.window.minimize()
            threading.Thread(target=self._watch, args=(proc, prof["id"], time.time()), daemon=True).start()
        except Exception as exc:
            self.log(f"Fehler: {exc}"); self.set_status(f"Fehler: {exc}", 0.0)
        finally:
            self.is_launching = False

    def _watch(self, proc, prof_id, start_ts):
        try:
            for line in iter(proc.stdout.readline, ""):
                if line.strip(): self.log(line.strip())
            proc.wait()
            self.running_sessions.pop(proc.pid, None)
            sec = max(0, int(time.time() - start_ts))
            for p in self.config["profiles"]:
                if p["id"] == prof_id:
                    p["playtime_sec"] = int(p.get("playtime_sec", 0)) + sec
            self._save_config(); self._invalidate_size_cache(prof_id)
            self.set_status("Bereit zum Starten.", 0.0)
        except Exception:
            self.running_sessions.pop(proc.pid, None)

    def open_folder(self, kind, profile_id=None):
        p = self.get_profile_dir(self.get_profile_by_id(profile_id))
        target = p / kind if kind in ("mods", "saves", "resourcepacks", "shaderpacks", "schematics", "screenshots", "logs") else p
        target.mkdir(parents=True, exist_ok=True); os.startfile(target)
        return {"ok": True}

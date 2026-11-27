import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import webview

from config import APP_DIR, APP_NAME, APP_VERSION, SKINS_DIR
from launcher_engine import ClientEngine
from ui_app import build_html_ui


def start_server(engine: ClientEngine):
    html_bytes = build_html_ui().encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def _json(self, obj, code=200):
            data = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _bytes(self, data, mime):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _body(self):
            ln = int(self.headers.get("Content-Length", "0"))
            return json.loads(self.rfile.read(ln).decode("utf-8")) if ln > 0 else {}

        def do_GET(self):
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            if parsed.path == "/":
                self._bytes(html_bytes, "text/html; charset=utf-8")
            elif parsed.path == "/api/state":
                self._json(engine.get_state())
            elif parsed.path == "/api/versions":
                self._json(engine.get_all_versions())
            elif parsed.path == "/api/servers":
                self._json(engine.get_servers())
            elif parsed.path == "/api/profile/details":
                self._json(engine.get_profile_details((qs.get("id") or [None])[0]))
            elif parsed.path == "/api/profile/screenshot":
                pid = (qs.get("id") or [None])[0]
                fn = Path((qs.get("file") or [""])[0]).name
                fp = engine.get_profile_dir(engine.get_profile_by_id(pid)) / "screenshots" / fn
                self._bytes(fp.read_bytes(), "image/png") if fp.exists() else self._json({}, 404)
            elif parsed.path == "/api/skins/image":
                fp = SKINS_DIR / f"{Path((qs.get('id') or [''])[0]).name}.png"
                self._bytes(fp.read_bytes(), "image/png") if fp.exists() else self._json({}, 404)
            elif parsed.path == "/api/ui/custom_bg":
                fp = APP_DIR / "custom_bg.png"
                self._bytes(fp.read_bytes(), "image/png") if fp.exists() else self._json({}, 404)
            else:
                self._json({}, 404)

        def do_POST(self):
            path = urlparse(self.path).path
            b = self._body()
            routes = {
                "/api/profiles/select": lambda: engine.select_profile(b.get("id", "")),
                "/api/profiles/save": lambda: engine.save_profile(b),
                "/api/profiles/delete": lambda: engine.delete_profile(b.get("id", "")),
                "/api/profile/check_updates": lambda: engine.check_mod_updates(b.get("profile_id")),
                "/api/profile/apply_updates": lambda: engine.apply_mod_updates(b.get("profile_id")),
                "/api/mods/toggle": lambda: engine.toggle_catalog_mod(b.get("slug", ""), bool(b.get("enabled")), b.get("profile_id")),
                "/api/mods/pack": lambda: engine.apply_mod_pack(b.get("pack_id", ""), b.get("profile_id")),
                "/api/mods/toggle_file": lambda: engine.toggle_file(b.get("filename", ""), b.get("profile_id")),
                "/api/mods/delete_file": lambda: engine.delete_file(b.get("filename", ""), b.get("profile_id")),
                "/api/mods/import": lambda: engine.import_jar_files(b.get("profile_id")),
                "/api/store/search": lambda: engine.search_store(b.get("query", ""), b.get("source", "modrinth"), b.get("profile_id")),
                "/api/store/install": lambda: engine.install_store_mod(b.get("project_id", ""), b.get("title", "Mod"), b.get("source", "modrinth"), b.get("web_url", ""), b.get("profile_id")),
                "/api/friends/add": lambda: engine.add_friend(b.get("name", "")),
                "/api/friends/remove": lambda: engine.remove_friend(b.get("id", "")),
                "/api/socials/save": lambda: engine.save_socials(b),
                "/api/skins/upload": lambda: engine.upload_skin(b.get("data_url", ""), b.get("name", "Skin")),
                "/api/skins/select": lambda: engine.select_skin(b.get("id", "default")),
                "/api/skins/delete": lambda: engine.delete_skin(b.get("id", "")),
                "/api/notifications/read": lambda: [n.update({"read": True}) for n in engine.notifications] and {"ok": True},
                "/api/cosmetics/save": lambda: engine.save_cosmetic(b.get("kind", ""), b.get("data_url", ""), b.get("name", "")),
                "/api/cosmetics/toggle": lambda: engine.toggle_cosmetic(b.get("kind", ""), bool(b.get("enabled"))),
                "/api/ui/settings": lambda: engine.update_ui(b),
                "/api/ui/upload_bg": lambda: engine.upload_bg(b.get("data_url", "")),
                "/api/clips/save": lambda: engine.update_clips(b),
                "/api/music/settings": lambda: engine.update_music(b),
                "/api/admin/unlock": lambda: engine.unlock_admin(b.get("password", "")),
                "/api/admin/settings": lambda: engine.update_admin(b),
                "/api/launch": lambda: engine.start_launch(b.get("mode", "normal"), b.get("server_ip"), b.get("world_name"), b.get("profile_id")),
                "/api/login": lambda: engine.login(),
                "/api/logout": lambda: engine.logout(),
                "/api/open_folder": lambda: engine.open_folder(b.get("kind", "mods"), b.get("profile_id")),
            }
            if path in routes:
                self._json(routes[path]())
            elif path == "/api/open_url":
                webbrowser.open(b.get("url", "https://gamefusionyt.pages.dev"))
                self._json({"ok": True})
            elif path == "/api/window/minimize":
                if engine.window:
                    engine.window.minimize()
                self._json({"ok": True})
            elif path == "/api/window/fullscreen":
                if engine.window:
                    engine.window.toggle_fullscreen()
                self._json({"ok": True})
            elif path == "/api/window/close":
                if engine.window:
                    engine.window.destroy()
                self._json({"ok": True})
            else:
                self._json({}, 404)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


if __name__ == "__main__":
    engine = ClientEngine()
    srv, port = start_server(engine)
    win = webview.create_window(
        title=f"{APP_NAME} v{APP_VERSION}",
        url=f"http://127.0.0.1:{port}/",
        width=1220,
        height=760,
        min_size=(1040, 650),
        frameless=True,
        easy_drag=False,
        background_color="#070910",
    )
    engine.window = win
    webview.start(gui="edgechromium")
    srv.shutdown()

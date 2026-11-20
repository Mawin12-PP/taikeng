#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Local Music Curator Server
Launches a dedicated local web interface on http://localhost:5050
Allows fast, keyboard-driven curation of 1,260 songs:
  - 30s audio preview playback
  - Single-click or Arrow-key curation (Keep / Exclude)
  - Artist / Language / Era filtering
  - One-click auto-save directly to data/Music_MasterData.json and .xlsx (with backup)
"""

import os
import sys
import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
import socket
import subprocess

try:
    from http.server import ThreadingHTTPServer as BaseServerClass
except ImportError:
    from http.server import HTTPServer as BaseServerClass

class DualStackServer(BaseServerClass):
    address_family = socket.AF_INET6

    def server_bind(self):
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except Exception:
            pass
        super().server_bind()
import urllib.parse
import shutil

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
DATA_XLSX = os.path.join(REPO_ROOT, "data", "Music_MasterData.xlsx")
BACKUP_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.backup.json")
HTML_FILE = os.path.join(REPO_ROOT, "tools", "music_curator.html")

PORT = 5050


class CuratorHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ["/", "/index.html"]:
            if not os.path.exists(HTML_FILE):
                self.send_error(404, "music_curator.html not found")
                return
            with open(HTML_FILE, "r", encoding="utf-8") as f:
                content = f.read().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        elif path == "/api/songs":
            if not os.path.exists(DATA_JSON):
                self._send_json({"error": "Music_MasterData.json not found"}, 404)
                return
            with open(DATA_JSON, "r", encoding="utf-8") as f:
                tracks = json.load(f)
            self._send_json({"total": len(tracks), "tracks": tracks})

        elif path.startswith("/audio/"):
            filename = urllib.parse.unquote(path.replace("/audio/", ""))
            filepath = os.path.join(REPO_ROOT, "assets", "audio", "previews", filename)
            if not os.path.exists(filepath):
                self.send_error(404, f"Audio file not found: {filename}")
                return
            file_size = os.path.getsize(filepath)
            mime = "audio/aac" if filename.endswith(".m4a") else "audio/mpeg"
            range_header = self.headers.get("Range")
            start = 0
            end = file_size - 1
            status_code = 200

            if range_header and range_header.startswith("bytes="):
                status_code = 206
                range_parts = range_header.replace("bytes=", "").split("-")
                if range_parts[0]:
                    start = int(range_parts[0])
                if len(range_parts) > 1 and range_parts[1]:
                    end = int(range_parts[1])

            start = max(0, min(start, file_size - 1))
            end = max(start, min(end, file_size - 1))
            content_length = end - start + 1

            self.send_response(status_code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(content_length))
            self.send_header("Accept-Ranges", "bytes")
            if status_code == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()

            try:
                with open(filepath, "rb") as f:
                    f.seek(start)
                    bytes_to_send = content_length
                    chunk_size = 64 * 1024
                    while bytes_to_send > 0:
                        chunk = f.read(min(bytes_to_send, chunk_size))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        bytes_to_send -= len(chunk)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass

        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/save":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                payload = json.loads(body.decode("utf-8"))
                excluded_ids = set(payload.get("excluded_ids", []))
                track_updates = payload.get("track_updates", {})

                with open(DATA_JSON, "r", encoding="utf-8") as f:
                    original_tracks = json.load(f)

                # Create backup if not already present
                if not os.path.exists(BACKUP_JSON):
                    shutil.copyfile(DATA_JSON, BACKUP_JSON)

                # Apply updates and filter out excluded tracks
                kept_tracks = []
                issues_count = 0
                for t in original_tracks:
                    tid = t.get("track_id")
                    if tid in excluded_ids:
                        continue
                    if tid in track_updates:
                        upd = track_updates[tid]
                        if "title" in upd and upd["title"]:
                            t["title"] = upd["title"]
                        if "issue_notes" in upd:
                            t["issue_notes"] = upd["issue_notes"]
                    if t.get("issue_notes"):
                        issues_count += 1
                    kept_tracks.append(t)

                # Save updated JSON
                with open(DATA_JSON, "w", encoding="utf-8") as f:
                    json.dump(kept_tracks, f, ensure_ascii=False, indent=2)

                # Save updated Excel
                try:
                    import pandas as pd
                    df = pd.DataFrame(kept_tracks)
                    if "tags" in df.columns:
                        df["tags"] = df["tags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
                    df.to_excel(DATA_XLSX, index=False, engine="openpyxl")
                except Exception as e:
                    print("Excel export error:", e)

                self._send_json({
                    "status": "success",
                    "original_count": len(original_tracks),
                    "excluded_count": len(excluded_ids),
                    "remaining_count": len(kept_tracks),
                    "issues_count": issues_count
                })
            except Exception as e:
                self._send_json({"status": "error", "message": str(e)}, 500)
        else:
            self.send_error(404, "Not Found")


def run():
    print(f"🎵 Music Curator Server starting (Dual Stack IPv4 + IPv6)...")
    try:
        server = DualStackServer(("::", PORT), CuratorHandler)
    except Exception as e:
        print(f"Dual-stack bind notice: {e}, falling back to IPv4 0.0.0.0")
        server = BaseServerClass(("0.0.0.0", PORT), CuratorHandler)

    url_local = f"http://127.0.0.1:{PORT}"
    url_name = f"http://localhost:{PORT}"
    print(f"🚀 Server is live at:")
    print(f"   ➜ {url_local}")
    print(f"   ➜ {url_name}")

    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
    ]
    chrome_launched = False
    for cp in chrome_paths:
        if os.path.exists(cp):
            try:
                subprocess.Popen([cp, url_local])
                print(f"🌐 Launched Google Chrome: {url_local}")
                chrome_launched = True
                break
            except Exception:
                pass
    if not chrome_launched:
        webbrowser.open(url_local)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server. Bye!")
        server.server_close()


if __name__ == "__main__":
    run()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Media Review Tool (landmark / logo / picture) - local web UI on http://localhost:5060

  python tools/media_review_server.py            # opens the browser
  python tools/media_review_server.py --no-open

Per item you see: the picture, the original tags/category, an editable name, and a field for a NEW image link.
"ต่อไป" skips without changing anything; "บันทึกและต่อไป" writes the edits.

Saved to: data/<X>_MasterData.json + .xlsx (backup taken once per run in data/backups/),
          new images downloaded to lenlearn-web/public/img/fix/<kind>/<id>.<ext>,
          web overrides (image-final.json / thai-landmark-images.json / dead-links.json) kept in sync,
          review progress in data/review_progress.json, every edit logged in data/expansion/review_tool_log.jsonl.
"""
import io
import json
import mimetypes
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
WEB = os.path.join(ROOT, "lenlearn-web")
PUB = os.path.join(WEB, "public")
HTML = os.path.join(ROOT, "tools", "media_review.html")
PROGRESS = os.path.join(DATA, "review_progress.json")
LOG = os.path.join(DATA, "expansion", "review_tool_log.jsonl")
PORT = 5060
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
RUN_STAMP = time.strftime("%Y%m%d_%H%M%S")
_backed = set()


def rj(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return default


def wj(p, obj, indent=2):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)


def detect_indent(p):
    head = open(p, encoding="utf-8").read(12)
    return 1 if head.startswith("[\n {") or head.startswith("[\r\n {") else 2


def backup(path):
    if path in _backed:
        return
    base = os.path.splitext(os.path.basename(path))[0]
    dst = os.path.join(DATA, "backups", f"{base}.backup_review_tool_{RUN_STAMP}.json")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(path, dst)
    _backed.add(path)


# ------------------------------------------------------------------ data sets
def master_path(kind):
    return os.path.join(DATA, {"picture": "Picture", "logo": "Logo", "landmark": "Geography"}[kind] + "_MasterData.json")


def web_effective_image(kind, rec):
    """The image the web game would actually show (overrides first)."""
    if kind == "picture":
        fin = rj(os.path.join(WEB, "scripts", "image-final.json"), {}) or {}
        return (fin.get("pictures") or {}).get(rec["image_id"]) or rec.get("image_url") or ""
    if kind == "logo":
        return rec.get("logo_url") or ""
    if rec["type"] == "thai_landmark":
        th = rj(os.path.join(WEB, "scripts", "thai-landmark-images.json"), {}) or {}
        return th.get(rec["code"]) or (rec.get("media_urls") or {}).get("photo") or ""
    return (rec.get("media_urls") or {}).get("photo") or ""


def to_item(kind, r, fin, th):
    if kind == "picture":
        img = (fin.get("pictures") or {}).get(r["image_id"]) or r.get("image_url") or ""
        tags = [r["category"]]
        for k, lab in (("is_photo_verified", "verified"), ("is_playable", "playable"), ("is_logo_graphic", "logo-graphic")):
            if r.get(k):
                tags.append(lab)
        if r.get("needs_thai_name"):
            tags.append("needs-thai-name")
        return {"id": r["image_id"], "image": img, "category": r["category"], "tags": tags,
                "name": r["answer_name"], "name2": None,
                "info": {"aliases": r.get("accept_aliases", ""), "hint": r.get("hint", ""), "license": r.get("license", "")}}
    if kind == "logo":
        z = r.get("zoom_config") or {}
        tags = [r["category"], "color-playable" if r.get("is_color_playable") else "not-color-playable"]
        if r.get("zoom_needs_review"):
            tags.append("zoom-needs-review")
        if r.get("batch"):
            tags.append("batch:" + r["batch"])
        return {"id": r["id"], "image": r.get("logo_url") or "", "category": r["category"], "tags": tags,
                "name": r["brand_name"], "name2": None,
                "info": {"palette": r.get("color_palette", ""), "zoom": f"x{z.get('zoom_level')} @ {z.get('focus_x')},{z.get('focus_y')}",
                         "name_th": r.get("name_th", ""), "aliases": r.get("accept_aliases", "")}}
    img = (th.get(r["code"]) if r["type"] == "thai_landmark" else None) or (r.get("media_urls") or {}).get("photo") or ""
    tags = [r["type"]] + list(r.get("tags") or [])
    if r.get("difficulty"):
        tags.append("difficulty:" + r["difficulty"])
    return {"id": r["code"], "image": img, "category": r["type"], "tags": tags,
            "name": r.get("name_th") or "", "name2": r.get("name_en") or "",
            "info": {"region": r.get("region", ""), "coords": f"{r.get('latitude')}, {r.get('longitude')}",
                     "hints": json.dumps(r.get("hints") or {}, ensure_ascii=False)}}


def load_items(kind):
    data = rj(master_path(kind), [])
    fin = rj(os.path.join(WEB, "scripts", "image-final.json"), {}) or {}
    th = rj(os.path.join(WEB, "scripts", "thai-landmark-images.json"), {}) or {}
    if kind == "landmark":
        data = [r for r in data if r["type"] in ("thai_landmark", "world_landmark")]
    prog = (rj(PROGRESS, {}) or {}).get(kind, {})
    items = []
    for r in data:
        it = to_item(kind, r, fin, th)
        it["status"] = prog.get(it["id"], "")
        items.append(it)
    return items


# ------------------------------------------------------------------ saving
def download_image(kind, id_, url):
    from PIL import Image
    req = urllib.request.Request(url, headers=UA)
    resp = urllib.request.urlopen(req, timeout=40)
    b = resp.read()
    ct = resp.headers.get("content-type", "")
    d = os.path.join(PUB, "img", "fix", kind)
    os.makedirs(d, exist_ok=True)
    for ext in ("jpg", "png", "svg"):
        old = os.path.join(d, f"{id_}.{ext}")
        if os.path.exists(old):
            os.remove(old)
    is_svg = "svg" in ct or url.lower().split("?")[0].endswith(".svg") or b.lstrip()[:5] in (b"<?xml", b"<svg ")
    if is_svg and b.lstrip()[:5] in (b"<?xml", b"<svg ", b"<!DOC"):
        ext = "svg"
        open(os.path.join(d, f"{id_}.svg"), "wb").write(b)
    else:
        im = Image.open(io.BytesIO(b))
        im.load()
        im.thumbnail((1200, 1200))
        if kind == "logo" or im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            ext = "png"
            im.convert("RGBA").save(os.path.join(d, f"{id_}.png"), optimize=True)
        else:
            ext = "jpg"
            im.convert("RGB").save(os.path.join(d, f"{id_}.jpg"), quality=85, optimize=True)
    return f"/img/fix/{kind}/{id_}.{ext}"


def clear_dead(pack, id_):
    p = os.path.join(WEB, "scripts", "dead-links.json")
    d = rj(p, None)
    if isinstance(d, list):
        n = [x for x in d if not (x.get("pack") == pack and x.get("id") == id_)]
        if len(n) != len(d):
            wj(p, n, 1)


def sync_xlsx(kind, rec, name, name2, new_img):
    import openpyxl
    try:
        if kind == "picture":
            p, sheets, key, cols = os.path.join(DATA, "Picture_MasterData.xlsx"), ["Picture_Reveal"], rec["image_id"], {"answer_name": name, "image_url": new_img}
            keycol = "image_id"
        elif kind == "logo":
            p, sheets, key, cols = os.path.join(DATA, "Logo_MasterData.xlsx"), [None], rec["id"], {"brand_name": name, "logo_url": new_img}
            keycol = "id"
        else:
            p = os.path.join(DATA, "Geography_MasterData.xlsx")
            sheets = ["Thai_Landmarks" if rec["type"] == "thai_landmark" else "World_Landmarks"]
            key, keycol = rec["code"], "code"
            cols = {"name_th": name, "name_en": name2, "photo_url": new_img}
        wb = openpyxl.load_workbook(p)
        ws = wb[sheets[0]] if sheets[0] else wb.worksheets[0]
        hdr = {c.value: i for i, c in enumerate(ws[1])}
        for row in ws.iter_rows(min_row=2):
            if row[hdr[keycol]].value == key:
                for c, v in cols.items():
                    if v is not None and c in hdr:
                        row[hdr[c]].value = v
                break
        wb.save(p)
        return True
    except Exception as e:
        print("xlsx sync failed:", e)
        return False


def save_item(body):
    kind, id_ = body["set"], body["id"]
    name, name2 = (body.get("name") or "").strip(), (body.get("name2") or "").strip()
    url = (body.get("image_url") or "").strip()
    path = master_path(kind)
    backup(path)
    indent = detect_indent(path)
    data = rj(path)
    key = {"picture": "image_id", "logo": "id", "landmark": "code"}[kind]
    rec = next((r for r in data if r.get(key) == id_), None)
    if rec is None:
        raise ValueError("id not found: " + id_)
    before = {"name": name, "image": None}
    changed = []
    new_img = None
    if url:
        new_img = download_image("picture" if kind == "picture" else kind, id_, url)
        if kind == "landmark":
            kind_dir = "landmark"
        changed.append("image")
    if kind == "picture":
        if name and name != rec["answer_name"]:
            changed.append("name"); before["name"] = rec["answer_name"]; rec["answer_name"] = name
            if "needs_thai_name" in rec:
                rec["needs_thai_name"] = False
        if new_img:
            rec["image_url"] = new_img
            rec["is_photo_verified"] = True
            rec["is_playable"] = True
            fp = os.path.join(WEB, "scripts", "image-final.json")
            fin = rj(fp, {"pictures": {}, "landmarks": {}}) or {"pictures": {}, "landmarks": {}}
            fin.setdefault("pictures", {})[id_] = new_img
            wj(fp, fin, 1)
            clear_dead("pictures", id_)
    elif kind == "logo":
        if name and name != rec["brand_name"]:
            changed.append("name"); before["name"] = rec["brand_name"]; rec["brand_name"] = name
        if new_img:
            rec["logo_url"] = new_img
            clear_dead("logos", id_)
    else:
        if name and name != rec.get("name_th"):
            changed.append("name_th"); rec["name_th"] = name
        if name2 and name2 != rec.get("name_en"):
            changed.append("name_en"); rec["name_en"] = name2
        if new_img:
            rec.setdefault("media_urls", {})["photo"] = new_img
            if rec["type"] == "thai_landmark":
                tp = os.path.join(WEB, "scripts", "thai-landmark-images.json")
                th = rj(tp, {}) or {}
                th[id_] = new_img
                wj(tp, th, 1)
            clear_dead("landmarks", id_)
    if changed:
        wj(path, data, indent)
        sync_xlsx(kind, rec, name or None, name2 or None, new_img)
    prog = rj(PROGRESS, {}) or {}
    prog.setdefault(kind, {})[id_] = "edited" if changed else "ok"
    wj(PROGRESS, prog, 1)
    if changed:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.strftime("%F %T"), "set": kind, "id": id_, "changed": changed, "name": name, "name2": name2,
                                "image_url": url, "saved_as": new_img}, ensure_ascii=False) + "\n")
    fin = rj(os.path.join(WEB, "scripts", "image-final.json"), {}) or {}
    th = rj(os.path.join(WEB, "scripts", "thai-landmark-images.json"), {}) or {}
    return {"ok": True, "changed": changed, "item": dict(to_item(kind, rec, fin, th), status=prog[kind][id_])}


def mark_item(body):
    prog = rj(PROGRESS, {}) or {}
    if body.get("status"):
        prog.setdefault(body["set"], {})[body["id"]] = body["status"]
    else:
        prog.setdefault(body["set"], {}).pop(body["id"], None)
    wj(PROGRESS, prog, 1)
    return {"ok": True}


def rebuild():
    r = subprocess.run(["node", "scripts/build-data.mjs"], cwd=WEB, capture_output=True, text=True, encoding="utf-8", shell=(os.name == "nt"))
    return {"ok": r.returncode == 0, "out": (r.stdout or "")[-1500:], "err": (r.stderr or "")[-800:]}


# ------------------------------------------------------------------ http
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                b = open(HTML, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            elif u.path == "/api/items":
                self.send_json(load_items(q["set"][0]))
            elif u.path.startswith("/pub/"):
                rel = urllib.parse.unquote(u.path[5:])
                fp = os.path.normpath(os.path.join(PUB, rel))
                if not fp.startswith(PUB) or not os.path.isfile(fp):
                    self.send_error(404)
                    return
                b = open(fp, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", mimetypes.guess_type(fp)[0] or "application/octet-stream")
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(b)
            else:
                self.send_error(404)
        except Exception as e:
            self.send_json({"ok": False, "error": str(e)}, 500)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/save":
                self.send_json(save_item(body))
            elif self.path == "/api/mark":
                self.send_json(mark_item(body))
            elif self.path == "/api/rebuild":
                self.send_json(rebuild())
            else:
                self.send_error(404)
        except Exception as e:
            self.send_json({"ok": False, "error": f"{type(e).__name__}: {e}"}, 500)


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = f"http://localhost:{PORT}/"
    print("Media review tool ->", url, "(Ctrl+C to stop)")
    if "--no-open" not in sys.argv:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

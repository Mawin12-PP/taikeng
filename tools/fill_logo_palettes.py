# -*- coding: utf-8 -*-
"""Fill empty color_palette in Logo_MasterData from the logo files themselves (SVG hex fills / raster dominant colours).
is_color_playable is set True only if a non-neutral colour covers a meaningful share. Usage: python tools/fill_logo_palettes.py [--apply]"""
import json, os, re, sys, collections, colorsys, shutil
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(ROOT, "data", "Logo_MasterData.json")
APPLY = "--apply" in sys.argv


def neutral(rgb):
    r, g, b = [x / 255 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return s < 0.2 or v < 0.15 or (v > 0.92 and s < 0.12)


def hexs(rgb):
    return '#%02X%02X%02X' % tuple(rgb)


def from_raster(path):
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    im.thumbnail((160, 160))
    px = [(r, g, b) for r, g, b, a in im.getdata() if a > 200 and not (r > 235 and g > 235 and b > 235)]
    if not px:
        return []
    acc = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r, g, b in px:
        a = acc[(r // 24, g // 24, b // 24)]
        a[0] += r; a[1] += g; a[2] += b; a[3] += 1
    tot = len(px)
    items = sorted(acc.values(), key=lambda a: -a[3])[:8]
    return [((a[0] // a[3], a[1] // a[3], a[2] // a[3]), a[3] / tot) for a in items]


def from_svg(txt):
    c = collections.Counter()
    for m in re.finditer(r'(?:fill|stop-color|stroke|color)\s*[:=]\s*["\']?\s*(#[0-9a-fA-F]{3,6})\b', txt):
        h = m.group(1)[1:]
        if len(h) == 3:
            h = ''.join(ch * 2 for ch in h)
        if len(h) == 6:
            c[tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))] += 1
    for m in re.finditer(r'fill\s*[:=]\s*["\']?(black|red|blue|green|yellow|orange)\b', txt):
        c[{'black': (0, 0, 0), 'red': (255, 0, 0), 'blue': (0, 0, 255), 'green': (0, 128, 0), 'yellow': (255, 255, 0), 'orange': (255, 165, 0)}[m.group(1)]] += 1
    for m in re.finditer(r'(?:fill|stop-color|stroke)\s*[:=]\s*["\']?\s*rgb\(\s*([\d.]+)(%?)\s*,\s*([\d.]+)%?\s*,\s*([\d.]+)%?\s*\)', txt):
        v = [float(m.group(i)) for i in (1, 3, 4)]
        if m.group(2):
            v = [x * 2.55 for x in v]
        c[tuple(int(round(x)) for x in v)] += 1
    if not c and re.search(r'<(path|polygon|rect|circle|ellipse)', txt):
        c[(0, 0, 0)] = 1  # SVG default fill is black
    tot = sum(c.values()) or 1
    return [(k, v / tot) for k, v in c.most_common() if not (k[0] > 235 and k[1] > 235 and k[2] > 235)]


def main():
    d = json.load(open(JS, encoding='utf-8'))
    changed = 0
    for r in d:
        if r['color_palette'].strip():
            continue
        p = os.path.join(ROOT, 'lenlearn-web', 'public', r['logo_url'].lstrip('/'))
        if not os.path.exists(p):
            print('missing file', r['id']); continue
        raw = open(p, 'rb').read()
        if raw[:4] in (b'\x89PNG', b'\xff\xd8\xff\xe0', b'\xff\xd8\xff\xe1') or raw[:3] == b'\xff\xd8\xff' or raw[:4] == b'RIFF':
            cols = from_raster(p)
        else:
            cols = from_svg(raw.decode('utf-8', 'ignore'))
        # merge near colours: keep up to 3 distinct
        out = []
        for c, share in cols:
            if all(sum(abs(a - b) for a, b in zip(c, o[0])) > 90 for o in out):
                out.append((c, share))
            if len(out) == 3:
                break
        if not out:
            print('no colours', r['id'], r['brand_name']); continue
        pal = ', '.join(hexs(c) for c, _ in out)
        playable = any((not neutral(c)) and s >= 0.08 for c, s in out)
        print(r['id'], r['brand_name'], pal, 'playable' if playable else 'mono')
        r['color_palette'] = pal
        r['is_color_playable'] = playable
        changed += 1
    print('filled', changed)
    if APPLY:
        bk = os.path.join(ROOT, 'data', 'backups', 'Logo_MasterData.backup_pre_palette.json')
        if not os.path.exists(bk):
            shutil.copy(JS, bk)
        json.dump(d, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        import openpyxl
        wb = openpyxl.load_workbook(os.path.join(ROOT, 'data', 'Logo_MasterData.xlsx'))
        ws = wb.active
        hdr = [c.value for c in ws[1]]
        ws.delete_rows(2, ws.max_row)
        for r in d:
            ws.append([json.dumps(r.get(h)) if h == 'zoom_config' and isinstance(r.get(h), dict) else r.get(h) for h in hdr])
        wb.save(os.path.join(ROOT, 'data', 'Logo_MasterData.xlsx'))


main()

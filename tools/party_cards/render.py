"""Draw full print cards (frame, Thai text, art) from HTML with headless Edge or Chrome.

Pillow on this machine has no libraqm, so Thai vowels and tone marks would be
placed wrongly. A browser shapes Thai text correctly, so each card is written as
an HTML page and screenshotted at 825x1125 px.
"""

from __future__ import annotations

import html
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from workbook import CardRow

CARD_W = 825
CARD_H = 1125
FONT_STACK = '"Leelawadee UI", "Leelawadee", Tahoma, sans-serif'

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

TEXT_ONLY_TYPES = {"คำแนะนำ"}
BACK_TYPES = {"ด้านหลัง"}

# Files whose change should re-render every card.
RENDER_SOURCES = [Path(__file__)]


def find_browser() -> str:
    env = os.environ.get("CARD_BROWSER")
    if env and Path(env).exists():
        return env
    for cand in BROWSER_CANDIDATES:
        if Path(cand).exists():
            return cand
    for name in ("msedge", "chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("No Edge or Chrome found. Set CARD_BROWSER to the browser .exe path.")


CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; width: %(w)dpx; height: %(h)dpx; overflow: hidden; }
body { font-family: %(font)s; color: #2B2233; }
.card {
  position: relative; width: %(w)dpx; height: %(h)dpx; background: var(--c);
  background-image:
    radial-gradient(circle at 15%% 8%%, rgba(255,255,255,.38), transparent 42%%),
    radial-gradient(circle at 90%% 96%%, rgba(0,0,0,.20), transparent 48%%);
}
/* 37.5 px bleed + ~22 px safe margin */
.inner {
  position: absolute; inset: 60px; border-radius: 46px; background: #FFF8EE;
  box-shadow: 0 10px 0 rgba(0,0,0,.18), inset 0 -8px 0 rgba(0,0,0,.05);
  display: flex; flex-direction: column; gap: 18px; padding: 24px;
}
.top { display: flex; justify-content: space-between; align-items: center; gap: 12px;
  font-size: 30px; font-weight: 700; color: #7A6B7E; }
.chip { background: var(--c); color: #fff; padding: 6px 20px; border-radius: 999px;
  font-size: 24px; font-weight: 700; white-space: nowrap;
  box-shadow: inset 0 -4px 0 rgba(0,0,0,.15); }
.art { flex: none; height: 560px; border-radius: 32px; overflow: hidden;
  background: color-mix(in srgb, var(--c) 30%%, #fff);
  box-shadow: inset 0 0 0 6px color-mix(in srgb, var(--c) 55%%, #fff); position: relative; }
.art img { width: 100%%; height: 100%%; object-fit: cover; display: block; }
.ph { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  font-size: 40px; font-weight: 700; color: rgba(0,0,0,.35);
  background: repeating-linear-gradient(45deg, transparent 0 28px, rgba(0,0,0,.06) 28px 56px); }
.name { font-size: 74px; font-weight: 800; text-align: center; line-height: 1.3; flex: none;
  white-space: nowrap; overflow: hidden; }
.skill { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; justify-content: center; font-size: 38px; line-height: 1.5; text-align: center;
  background: color-mix(in srgb, var(--c) 16%%, #fff); border-radius: 26px; padding: 16px 26px; }
.rules { flex: 1 1 auto; min-height: 0; font-size: 46px; line-height: 1.5; margin: 0;
  padding: 30px 34px 30px 76px; border-radius: 30px;
  display: flex; flex-direction: column; justify-content: center;
  background: color-mix(in srgb, var(--c) 14%%, #fff); }
.rules li { margin-bottom: 14px; }
.ph-nb { white-space: nowrap; }
.back .inner { background: var(--c); box-shadow: inset 0 0 0 10px rgba(255,255,255,.55);
  align-items: center; justify-content: center;
  background-image: radial-gradient(rgba(255,255,255,.22) 3px, transparent 4px);
  background-size: 44px 44px; }
.back .title { font-size: 92px; font-weight: 800; color: #fff; text-align: center; line-height: 1.2;
  padding: 30px 40px; text-shadow: 0 6px 0 rgba(0,0,0,.22); }
.back .brand { font-size: 30px; font-weight: 700; color: rgba(255,255,255,.85); letter-spacing: 4px; }
.medal { flex: 1 1 auto; display: flex; align-items: center; justify-content: center; }
.medal div { width: 440px; height: 440px; border-radius: 50%%; background: var(--c);
  box-shadow: inset 0 -16px 0 rgba(0,0,0,.18), 0 10px 0 rgba(0,0,0,.15);
  display: flex; align-items: center; justify-content: center; text-align: center;
  color: #fff; font-size: 150px; font-weight: 800; }
"""

# Shrinks any [data-fit] element until its content fits, so long Thai text never overflows.
FIT_JS = """
<script>
document.querySelectorAll('[data-fit]').forEach(function (el) {
  var size = parseFloat(getComputedStyle(el).fontSize), min = parseFloat(el.dataset.fit);
  // data-box: "width" = single line, shrink until it fits the width; "self" = the element's own box.
  var mode = el.dataset.box, box = mode === 'self' ? el : el.parentElement;
  function over() {
    if (el.scrollWidth > el.clientWidth + 1) return true;
    return mode !== 'width' && box.scrollHeight > box.clientHeight + 1;
  }
  while (over() && size > min) { size -= 1; el.style.fontSize = size + 'px'; }
});
</script>
"""


def _e(text: str) -> str:
    return html.escape(text or "")


def _phrases(text: str) -> str:
    """Keep each space-separated Thai phrase on one line.

    Chromium's Thai dictionary breaks some words wrongly (e.g. "แล้วก|ลาย"),
    so lines may only wrap at the spaces the workbook text already has.
    """
    return " ".join(f'<span class="ph-nb">{_e(w)}</span>' for w in (text or "").split())


def card_html(card: CardRow, art_path: Path | None, placeholder: bool) -> str:
    color = card.border_hex or "#E8B04A"
    top = (
        f'<div class="top"><span>{_e(card.game_name)}</span>'
        f'<span class="chip">{_e(card.side or card.card_type)}</span></div>'
    )

    if card.card_type in BACK_TYPES:
        body = (
            '<div class="card back"><div class="inner">'
            f'<div class="title" data-fit="48">{_e(card.name or card.game_name)}</div>'
            '<div class="brand">TAIKENG PARTY</div>'
            "</div></div>"
        )
    elif card.card_type in TEXT_ONLY_TYPES:
        items = [s.strip() for s in card.skill.split("/") if s.strip()]
        lis = "".join(f"<li>{_phrases(s)}</li>" for s in items)
        body = (
            f'<div class="card"><div class="inner">{top}'
            f'<div class="name" data-fit="36" data-box="width">{_e(card.name)}</div>'
            f'<ul class="rules" data-fit="22" data-box="self">{lis}</ul>'
            "</div></div>"
        )
    else:
        if art_path is not None:
            visual = f'<div class="art"><img src="{art_path.resolve().as_uri()}"></div>'
        elif card.needs_art or placeholder:
            label = f"ART {card.id}" if placeholder else ""
            visual = f'<div class="art"><div class="ph">{_e(label)}</div></div>'
        else:
            # Token without art: a medal with the first character of the name.
            visual = f'<div class="medal"><div>{_e(card.name[:1])}</div></div>'
        skill = f'<div class="skill" data-fit="20" data-box="self"><div>{_phrases(card.skill)}</div></div>' if card.skill else ""
        body = (
            f'<div class="card"><div class="inner">{top}{visual}'
            f'<div class="name" data-fit="36" data-box="width">{_e(card.name)}</div>{skill}'
            "</div></div>"
        )

    css = CSS % {"w": CARD_W, "h": CARD_H, "font": FONT_STACK}
    return (
        '<!doctype html><html lang="th"><head><meta charset="utf-8">'
        f"<style>{css}</style></head><body style=\"--c:{_e(color)}\">{body}{FIT_JS}</body></html>"
    )


def _screenshot(browser: str, html_path: Path, out_png: Path, profile_dir: Path) -> None:
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        "--allow-file-access-from-files",
        "--force-device-scale-factor=1",
        f"--user-data-dir={profile_dir}",
        f"--window-size={CARD_W},{CARD_H}",
        "--virtual-time-budget=3000",
        f"--screenshot={out_png}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True, timeout=90)
    if not out_png.exists():
        raise RuntimeError(f"Browser produced no screenshot for {html_path.name}")


def render_cards(
    jobs: list[tuple[CardRow, Path | None, Path]],
    placeholder: bool = False,
    workers: int = 4,
) -> int:
    """Render (card, art_path_or_None, dst_png) jobs. Returns the number rendered."""
    if not jobs:
        return 0
    browser = find_browser()
    with tempfile.TemporaryDirectory(prefix="party_cards_") as tmp:
        tmp_dir = Path(tmp)

        def run(job_index: int, job: tuple[CardRow, Path | None, Path]) -> None:
            card, art, dst = job
            page = tmp_dir / f"{card.id}.html"
            page.write_text(card_html(card, art, placeholder), encoding="utf-8")
            shot = tmp_dir / f"{card.id}.png"
            profile = tmp_dir / f"profile{job_index % workers}"
            _screenshot(browser, page, shot, profile)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(shot) as im:
                im = im.convert("RGB")
                if im.size != (CARD_W, CARD_H):
                    im = im.crop((0, 0, CARD_W, CARD_H))
                im.save(dst, format="PNG", dpi=(300, 300))

        # One worker per profile dir: split jobs into lanes so no profile is shared at once.
        lanes: list[list[tuple[int, tuple[CardRow, Path | None, Path]]]] = [[] for _ in range(workers)]
        for i, job in enumerate(jobs):
            lanes[i % workers].append((i, job))

        def run_lane(lane: list[tuple[int, tuple[CardRow, Path | None, Path]]]) -> None:
            for i, job in lane:
                run(i, job)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            for fut in [pool.submit(run_lane, lane) for lane in lanes if lane]:
                fut.result()
    return len(jobs)

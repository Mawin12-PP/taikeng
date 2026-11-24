"""CLI pipeline for party board game card images, prompts, and exports."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from workbook import CardRow, load_cards, update_image_links  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKBOOK_PATH = REPO_ROOT / "docs" / "party-cards.xlsx"
BACKUP_PATH = REPO_ROOT / "docs" / "party-cards.backup.xlsx"

ASSETS_DIR = REPO_ROOT / "assets" / "party-cards"
RAW_DIR = ASSETS_DIR / "raw"
CUTOUT_DIR = ASSETS_DIR / "cutout"
PRINT_DIR = ASSETS_DIR / "print"
REPORT_PATH = ASSETS_DIR / "report.md"

WEB_DIR = REPO_ROOT / "taikeng-web" / "public" / "party" / "cards"
PROMPTS_DIR = REPO_ROOT / "docs" / "party-cards-prompts"
FIGMA_CSV_PATH = REPO_ROOT / "docs" / "party-cards-figma.csv"

RAW_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
PRINT_WIDTH = 825
PRINT_HEIGHT = 1125
PRINT_RATIO = PRINT_WIDTH / PRINT_HEIGHT
PRINT_DPI = (300, 300)
WEB_WIDTH = 600
WEB_QUALITY = 82
REMBG_MODEL = "isnet-general-use"


@dataclass
class IngestResult:
    raw_dir: Path
    matched: dict[str, Path]
    duplicates: dict[str, list[Path]]
    unmatched: list[Path]
    missing: list[CardRow]


def ensure_layout(cards: list[CardRow]) -> None:
    game_codes = sorted({c.game_code for c in cards if c.game_code})
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for code in game_codes:
        (RAW_DIR / code).mkdir(parents=True, exist_ok=True)
        (CUTOUT_DIR / code).mkdir(parents=True, exist_ok=True)
        (PRINT_DIR / code).mkdir(parents=True, exist_ok=True)
        (WEB_DIR / code.lower()).mkdir(parents=True, exist_ok=True)


def _cutout_path(card: CardRow) -> Path:
    return CUTOUT_DIR / card.game_code / f"{card.id}.png"


def _print_path(card: CardRow) -> Path:
    return PRINT_DIR / card.game_code / f"{card.id}.png"


def _web_path(card: CardRow) -> Path:
    return WEB_DIR / card.game_code.lower() / f"{card.id}.webp"


def _is_up_to_date(src: Path, dst: Path) -> bool:
    return dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime


def _resolve_raw_dir(raw_arg: str | None) -> Path:
    if not raw_arg:
        return RAW_DIR
    p = Path(raw_arg)
    if not p.is_absolute():
        p = (Path.cwd() / p).resolve()
    return p


def _match_card_id(file_path: Path, valid_ids: set[str], pattern: re.Pattern[str]) -> str | None:
    stem = file_path.stem
    found_ids: set[str] = set()
    for match in pattern.finditer(stem):
        code = match.group(1).upper()
        num = int(match.group(2))
        candidates = (
            f"{code}-{num:02d}",
            f"{code}-{match.group(2)}",
            f"{code}-{num}",
        )
        for cand in candidates:
            if cand in valid_ids:
                found_ids.add(cand)
                break
    if len(found_ids) == 1:
        return next(iter(found_ids))
    return None


def scan_raw(raw_dir: Path, cards: list[CardRow]) -> IngestResult:
    valid_ids = {c.id for c in cards}
    codes = sorted({c.game_code for c in cards if c.game_code}, key=len, reverse=True)
    codes_alt = "|".join(re.escape(code) for code in codes)
    pattern = re.compile(rf"(?<![A-Za-z])({codes_alt})[-_ ]?(\d+)(?!\d)", re.IGNORECASE)

    grouped: dict[str, list[Path]] = defaultdict(list)
    unmatched: list[Path] = []

    if raw_dir.exists():
        files = sorted(
            p for p in raw_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in RAW_EXTENSIONS
        )
        for file_path in files:
            card_id = _match_card_id(file_path, valid_ids, pattern)
            if card_id is None:
                unmatched.append(file_path)
            else:
                grouped[card_id].append(file_path)

    matched: dict[str, Path] = {}
    duplicates: dict[str, list[Path]] = {}
    for card_id, paths in sorted(grouped.items()):
        ordered = sorted(paths, key=lambda p: (p.stat().st_mtime, str(p)), reverse=True)
        matched[card_id] = ordered[0]
        if len(ordered) > 1:
            duplicates[card_id] = ordered[1:]

    missing = [c for c in cards if c.needs_art and c.id not in matched]
    return IngestResult(
        raw_dir=raw_dir,
        matched=matched,
        duplicates=duplicates,
        unmatched=unmatched,
        missing=missing,
    )


def cmd_prompts(cards: list[CardRow]) -> None:
    ensure_layout(cards)
    # Only cards that get AI art need a prompt; the rest are drawn by render.py.
    art_cards = [c for c in cards if c.needs_art]

    all_csv_path = PROMPTS_DIR / "all.csv"
    with all_csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "game", "card name", "prompt"])
        for c in art_cards:
            writer.writerow([c.id, c.game_name, c.name, c.prompt])

    by_game: dict[str, list[CardRow]] = defaultdict(list)
    for c in art_cards:
        by_game[c.game_code].append(c)

    for code, game_cards in by_game.items():
        txt_path = PROMPTS_DIR / f"{code}.txt"
        lines = [f"{c.id}: {c.prompt}" for c in game_cards]
        txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        f"[prompts] Wrote {len(art_cards)} prompts to {all_csv_path.relative_to(REPO_ROOT)} "
        f"and {len(by_game)} game .txt files in {PROMPTS_DIR.relative_to(REPO_ROOT)}/"
    )


def cmd_ingest(cards: list[CardRow], raw_dir: Path) -> IngestResult:
    ensure_layout(cards)
    result = scan_raw(raw_dir, cards)
    print(
        f"[ingest] Scanned {raw_dir}: matched {len(result.matched)}/{len(cards)}, "
        f"missing {len(result.missing)}, duplicates {sum(len(v) for v in result.duplicates.values())}, "
        f"unmatched {len(result.unmatched)}"
    )
    return result


def cmd_cutout(cards: list[CardRow], raw_dir: Path) -> None:
    ensure_layout(cards)
    ingest = scan_raw(raw_dir, cards)

    pending: list[tuple[CardRow, Path, Path]] = []
    skipped = 0
    for card in cards:
        raw_path = ingest.matched.get(card.id)
        if raw_path is None:
            continue
        dst = _cutout_path(card)
        if _is_up_to_date(raw_path, dst):
            skipped += 1
            continue
        pending.append((card, raw_path, dst))

    if not pending:
        print(f"[cutout] Done: created 0, skipped {skipped} up-to-date")
        return

    try:
        from rembg import new_session, remove
    except ImportError:
        print(
            "Error: 'rembg' is not installed. Install dependencies with:\n"
            "  python -m pip install -r tools/party_cards/requirements.txt",
            file=sys.stderr,
        )
        sys.exit(1)

    session = new_session(REMBG_MODEL)
    created = 0
    for _card, raw_path, dst in pending:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(raw_path) as im:
            im = ImageOps.exif_transpose(im).convert("RGBA")
            out = remove(im, session=session)
            out.save(dst, format="PNG")
        created += 1

    print(f"[cutout] Done: created {created}, skipped {skipped} up-to-date")


def _to_rgb(im: Image.Image) -> Image.Image:
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        return bg
    if im.mode != "RGB":
        return im.convert("RGB")
    return im


def _center_crop_to_ratio(im: Image.Image, target_ratio: float) -> Image.Image:
    w, h = im.size
    current_ratio = w / h
    if abs(current_ratio - target_ratio) < 1e-6:
        return im
    if current_ratio > target_ratio:
        new_w = max(1, round(h * target_ratio))
        left = (w - new_w) // 2
        return im.crop((left, 0, left + new_w, h))
    new_h = max(1, round(w / target_ratio))
    top = (h - new_h) // 2
    return im.crop((0, top, w, top + new_h))


def cmd_print(cards: list[CardRow], raw_dir: Path, placeholder: bool = False, force: bool = False) -> None:
    """Render full cards (frame + Thai text + art) to print/ at 825x1125.

    Cards that need AI art are skipped until their raw image exists, unless
    --placeholder is given (then a striped box stands in for the art).
    """
    from render import RENDER_SOURCES, render_cards

    ensure_layout(cards)
    ingest = scan_raw(raw_dir, cards)
    base_mtime = max(p.stat().st_mtime for p in [WORKBOOK_PATH, *RENDER_SOURCES])

    jobs: list[tuple[CardRow, Path | None, Path]] = []
    skipped = 0
    waiting_art = 0
    for card in cards:
        raw_path = ingest.matched.get(card.id)
        if card.needs_art and raw_path is None and not placeholder:
            waiting_art += 1
            continue
        dst = _print_path(card)
        src_mtime = max(base_mtime, raw_path.stat().st_mtime if raw_path else 0)
        if not force and not placeholder and dst.exists() and dst.stat().st_mtime >= src_mtime:
            skipped += 1
            continue
        jobs.append((card, raw_path, dst))

    created = render_cards(jobs, placeholder=placeholder)
    print(
        f"[print] Done: rendered {created}, skipped {skipped} up-to-date, "
        f"waiting for art {waiting_art}"
    )


def cmd_web(cards: list[CardRow]) -> None:
    ensure_layout(cards)
    created = 0
    skipped = 0
    for card in cards:
        src = _print_path(card)
        if not src.exists():
            continue
        dst = _web_path(card)
        if _is_up_to_date(src, dst):
            skipped += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            rgb = _to_rgb(im)
            target_h = max(1, round(rgb.height * WEB_WIDTH / rgb.width))
            resized = rgb.resize((WEB_WIDTH, target_h), Image.Resampling.LANCZOS)
            resized.save(dst, format="WEBP", quality=WEB_QUALITY)
        created += 1

    print(f"[web] Done: created {created}, skipped {skipped} up-to-date")


def cmd_link(cards: list[CardRow]) -> None:
    links_by_id: dict[str, str] = {}
    for card in cards:
        p = _print_path(card)
        if p.exists():
            links_by_id[card.id] = p.relative_to(REPO_ROOT).as_posix()

    updated, backup_created = update_image_links(WORKBOOK_PATH, BACKUP_PATH, links_by_id)
    backup_note = f" (backup created at {BACKUP_PATH.relative_to(REPO_ROOT)})" if backup_created else ""
    print(
        f"[link] Checked {len(links_by_id)} print images, updated {updated} row(s) in "
        f"{WORKBOOK_PATH.relative_to(REPO_ROOT)}{backup_note}"
    )


def cmd_figma(cards: list[CardRow]) -> None:
    FIGMA_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with_image = 0
    with FIGMA_CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "game", "type", "name", "side", "border_hex", "skill", "count", "image"])
        for c in cards:
            p = _print_path(c)
            if p.exists():
                image_val = str(p.resolve())
                with_image += 1
            else:
                image_val = ""
            writer.writerow([
                c.id,
                c.game_name,
                c.card_type,
                c.name,
                c.side,
                c.border_hex,
                c.skill,
                c.count,
                image_val,
            ])

    print(
        f"[figma] Wrote {len(cards)} rows ({with_image} with image) to "
        f"{FIGMA_CSV_PATH.relative_to(REPO_ROOT)}"
    )


def _rel_display(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def cmd_report(cards: list[CardRow], game_map: dict[str, str], raw_dir: Path) -> None:
    ensure_layout(cards)
    ingest = scan_raw(raw_dir, cards)

    by_game: dict[str, list[CardRow]] = defaultdict(list)
    for c in cards:
        by_game[c.game_code].append(c)

    cutout_count = sum(1 for c in cards if _cutout_path(c).exists())
    print_count = sum(1 for c in cards if _print_path(c).exists())
    web_count = sum(1 for c in cards if _web_path(c).exists())
    dup_count = sum(len(v) for v in ingest.duplicates.values())

    lines: list[str] = [
        "# Party Cards Asset Report",
        "",
        f"- Raw source: `{_rel_display(raw_dir)}`",
        f"- Total cards: **{len(cards)}**",
        f"- Raw found: **{len(ingest.matched)}/{len(cards)}**",
        f"- Cutout: **{cutout_count}/{len(cards)}**",
        f"- Print: **{print_count}/{len(cards)}**",
        f"- Web: **{web_count}/{len(cards)}**",
        f"- Missing IDs: **{len(ingest.missing)}**",
        f"- Duplicate raw files: **{dup_count}**",
        f"- Unmatched raw files: **{len(ingest.unmatched)}**",
        "",
    ]

    for code, game_cards in by_game.items():
        game_title = game_map.get(code, code)
        game_raw = sum(1 for c in game_cards if c.id in ingest.matched)
        lines.append(f"## {code} — {game_title} ({game_raw}/{len(game_cards)} raw)")
        lines.append("")
        lines.append("| id | card name | raw found | cutout | print | web |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for c in game_cards:
            raw_mark = "Yes" if c.id in ingest.matched else "No"
            cutout_mark = "Yes" if _cutout_path(c).exists() else "No"
            print_mark = "Yes" if _print_path(c).exists() else "No"
            web_mark = "Yes" if _web_path(c).exists() else "No"
            safe_name = c.name.replace("|", "\\|")
            lines.append(
                f"| {c.id} | {safe_name} | {raw_mark} | {cutout_mark} | {print_mark} | {web_mark} |"
            )
        lines.append("")

    lines.append("## Missing IDs")
    lines.append("")
    if ingest.missing:
        for c in ingest.missing:
            lines.append(f"- `{c.id}` ({c.game_code}) — {c.name}")
    else:
        lines.append("- None")
    lines.append("")

    lines.append("## Duplicate Raw Files")
    lines.append("")
    if ingest.duplicates:
        for card_id, older in sorted(ingest.duplicates.items()):
            kept = _rel_display(ingest.matched[card_id])
            older_str = ", ".join(f"`{_rel_display(p)}`" for p in older)
            lines.append(f"- `{card_id}`: kept `{kept}`; ignored older: {older_str}")
    else:
        lines.append("- None")
    lines.append("")

    lines.append("## Unmatched Raw Files")
    lines.append("")
    if ingest.unmatched:
        for p in ingest.unmatched:
            lines.append(f"- `{_rel_display(p)}`")
    else:
        lines.append("- None")
    lines.append("")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print(
        f"[report] Wrote {REPORT_PATH.relative_to(REPO_ROOT)} | "
        f"raw {len(ingest.matched)}/{len(cards)}, cutout {cutout_count}, "
        f"print {print_count}, web {web_count}, missing {len(ingest.missing)}, "
        f"duplicates {dup_count}, unmatched {len(ingest.unmatched)}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cards.py",
        description="Party board game card asset pipeline",
    )
    parser.add_argument(
        "--raw",
        default=None,
        help="Optional override directory to scan for raw images (default: assets/party-cards/raw)",
    )

    sub_parent = argparse.ArgumentParser(add_help=False)
    sub_parent.add_argument(
        "--raw",
        default=argparse.SUPPRESS,
        help="Optional override directory to scan for raw images (default: assets/party-cards/raw)",
    )

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prompts", parents=[sub_parent], help="Generate all.csv and per-game .txt prompts")
    sub.add_parser("ingest", parents=[sub_parent], help="Scan raw images and match to card IDs")
    sub.add_parser("cutout", parents=[sub_parent], help="Remove background locally with rembg")
    p_print = sub.add_parser("print", parents=[sub_parent], help="Render full 825x1125 cards (frame, Thai text, art)")
    p_print.add_argument("--placeholder", action="store_true", help="Render every card, with a striped box where art is missing")
    p_print.add_argument("--force", action="store_true", help="Re-render even if up to date")
    sub.add_parser("web", parents=[sub_parent], help="Convert print PNGs to 600px WebP for taikeng-web")
    sub.add_parser("link", parents=[sub_parent], help="Write print image relative paths into Excel column N")
    sub.add_parser("figma", parents=[sub_parent], help="Export docs/party-cards-figma.csv")
    sub.add_parser("report", parents=[sub_parent], help="Generate assets/party-cards/report.md")
    sub.add_parser("all", parents=[sub_parent], help="Run all pipeline steps in order")
    return parser


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)
    raw_dir = _resolve_raw_dir(args.raw)

    cards, game_map = load_cards(WORKBOOK_PATH)

    cmd = args.command
    if cmd == "prompts":
        cmd_prompts(cards)
    elif cmd == "ingest":
        cmd_ingest(cards, raw_dir)
    elif cmd == "cutout":
        cmd_cutout(cards, raw_dir)
    elif cmd == "print":
        cmd_print(cards, raw_dir, placeholder=args.placeholder, force=args.force)
    elif cmd == "web":
        cmd_web(cards)
    elif cmd == "link":
        cmd_link(cards)
    elif cmd == "figma":
        cmd_figma(cards)
    elif cmd == "report":
        cmd_report(cards, game_map, raw_dir)
    elif cmd == "all":
        cmd_prompts(cards)
        cmd_ingest(cards, raw_dir)
        cmd_cutout(cards, raw_dir)
        cmd_print(cards, raw_dir)
        cmd_web(cards)
        cmd_link(cards)
        cmd_figma(cards)
        cmd_report(cards, game_map, raw_dir)


if __name__ == "__main__":
    main()

"""Workbook reader and safe link-column updater for docs/party-cards.xlsx."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

import openpyxl

CARD_SHEET = "การ์ดทั้งหมด"
GAME_SHEET = "เกม"
BORDER_SHEET = "ฝั่งและสีขอบ"

LINK_COL_INDEX = 14  # Column N (ลิงก์รูป)

# Card types that get AI character art. Other types (คำแนะนำ, ด้านหลัง, โทเค็น)
# are drawn by code only; a โทเค็น still uses art if a raw image exists.
ART_CARD_TYPES = {"บทบาท", "เวท", "กองกลาง", "การ์ดผู้เล่น"}

GAME_THEMES: dict[str, str] = {
    "CN": "secret spy agency dossier room with subtle spotlight and blueprint atmosphere",
    "HC": "colorful modern art studio with glowing color spectrum bokeh",
    "ON": "misty moonlit medieval village at twilight with glowing full moon and shadows",
    "WW": "dark enchanted forest village at night with glowing lanterns and eerie mist",
    "BR": "gothic masquerade castle hall with velvet shadows, rose petals, and candlelight",
    "IN": "mysterious cozy parlor table with warm candlelight and secret whisper mood",
    "WL": "retro-futuristic cosmic radio wave studio with glowing frequency arcs",
    "CP": "opulent futuristic city council chamber with moody neon and gold intrigue",
    "AV": "Arthurian Camelot stone castle hall with mystical torchlight and mist",
}


@dataclass(frozen=True)
class CardRow:
    row_index: int
    id: str
    game_code: str
    game_name: str
    card_type: str
    name: str
    original_name: str
    side: str
    border_hex: str
    skill: str
    count: int | str
    character_desc: str
    bg_color: str
    prompt: str
    image_link: str
    notes: str

    @property
    def needs_art(self) -> bool:
        return self.card_type in ART_CARD_TYPES


def _as_str(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def build_prompt(
    character_desc: str,
    bg_color: str,
    card_name: str = "",
    game_code: str = "",
) -> str:
    del card_name  # Intentionally omitted so generated art has no embedded text.
    theme = GAME_THEMES.get(game_code, "")
    bg_phrase = f"{bg_color} background in a {theme}" if theme else f"{bg_color} background"
    # Art only: the card frame, name and skill text are drawn by render.py.
    return (
        "3D claymorphic character illustration, single character centered, front-facing, "
        f"matte soft clay toy texture, cute chibi {character_desc}, "
        f"soft blurred {bg_phrase}, "
        "soft studio rim lighting, playful dark fantasy miniature aesthetic, clean composition, "
        "no text, no letters, no border, no frame, no card, no watermark"
    )


def load_cards(workbook_path: Path) -> tuple[list[CardRow], dict[str, str]]:
    """Read cards and lookup maps from workbook, rebuilding formula columns in Python."""
    wb = openpyxl.load_workbook(workbook_path, data_only=False, read_only=True)
    try:
        game_map: dict[str, str] = {}
        ws_games = wb[GAME_SHEET]
        for row in ws_games.iter_rows(min_row=2, values_only=True):
            code = _as_str(row[0] if len(row) > 0 else None)
            thai_name = _as_str(row[1] if len(row) > 1 else None)
            if code and thai_name and code != "รวม":
                game_map[code] = thai_name

        border_map: dict[str, str] = {}
        ws_borders = wb[BORDER_SHEET]
        for row in ws_borders.iter_rows(min_row=2, values_only=True):
            side = _as_str(row[0] if len(row) > 0 else None)
            hex_color = _as_str(row[1] if len(row) > 1 else None)
            if side and hex_color:
                border_map[side] = hex_color

        cards: list[CardRow] = []
        ws_cards = wb[CARD_SHEET]
        for row_idx, row in enumerate(ws_cards.iter_rows(min_row=2, values_only=True), start=2):
            card_id = _as_str(row[0] if len(row) > 0 else None)
            if not card_id:
                continue
            game_code = _as_str(row[1] if len(row) > 1 else None)
            card_type = _as_str(row[3] if len(row) > 3 else None)
            card_name = _as_str(row[4] if len(row) > 4 else None)
            original_name = _as_str(row[5] if len(row) > 5 else None)
            side = _as_str(row[6] if len(row) > 6 else None)
            skill = _as_str(row[8] if len(row) > 8 else None)
            raw_count = row[9] if len(row) > 9 else ""
            count: int | str = "" if raw_count is None else raw_count
            character_desc = _as_str(row[10] if len(row) > 10 else None)
            bg_color = _as_str(row[11] if len(row) > 11 else None)
            image_link = _as_str(row[13] if len(row) > 13 else None)
            notes = _as_str(row[14] if len(row) > 14 else None)

            cards.append(
                CardRow(
                    row_index=row_idx,
                    id=card_id,
                    game_code=game_code,
                    game_name=game_map.get(game_code, ""),
                    card_type=card_type,
                    name=card_name,
                    original_name=original_name,
                    side=side,
                    border_hex=border_map.get(side, ""),
                    skill=skill,
                    count=count,
                    character_desc=character_desc,
                    bg_color=bg_color,
                    prompt=build_prompt(character_desc, bg_color, card_name, game_code),
                    image_link=image_link,
                    notes=notes,
                )
            )
    finally:
        wb.close()

    return cards, game_map


def update_image_links(
    workbook_path: Path,
    backup_path: Path,
    links_by_id: dict[str, str],
) -> tuple[int, bool]:
    """Update only column N (ลิงก์รูป) for IDs present in links_by_id.

    Creates a backup before the first write and loads without data_only so
    all Excel formulas in columns C, H, M and summary sheets survive intact.
    Returns (updated_count, backup_created).
    """
    wb = openpyxl.load_workbook(workbook_path, data_only=False)
    updated = 0
    backup_created = False
    try:
        ws = wb[CARD_SHEET]
        for row_idx in range(2, ws.max_row + 1):
            card_id = _as_str(ws.cell(row_idx, 1).value)
            if card_id in links_by_id:
                new_val = links_by_id[card_id]
                cell = ws.cell(row_idx, LINK_COL_INDEX)
                if _as_str(cell.value) != new_val:
                    cell.value = new_val
                    updated += 1

        if updated > 0:
            if not backup_path.exists():
                backup_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(workbook_path, backup_path)
                backup_created = True
            wb.save(workbook_path)
    finally:
        wb.close()

    return updated, backup_created

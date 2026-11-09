#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Split full song lyrics into THREE NON-OVERLAPPING sections, one per game level.

  easy   = chorus (most repeated stanza)          -> most recognisable
  medium = earliest non-chorus stanza (verse 1)   -> less recognisable
  hard   = a later non-chorus stanza (verse 2 / bridge) -> least recognisable

Rules enforced:
  * no normalised line appears in more than one section
  * adlib-only stanzas (ooh / la la / yeah ...) are skipped
  * medium/hard prefer stanzas that do NOT contain the song title
  * a level that cannot be filled is None (never faked, never copied from another level)

Input is plain lyrics with blank lines between stanzas (LRCLIB `plainLyrics`).
No network access in this module.
"""
import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional

MAX_LINES = 4
MIN_CHARS = 20
TAG_RE = re.compile(r"^\s*[\[\(][^\]\)]{1,30}[\]\)]\s*$")  # [Chorus] / (x2) alone on a line
ADLIB_RE = re.compile(
    r"^(?:[\W_]*(?:ooh+|oh+|ah+|yeah+|na+|la+|hey+|woo+|whoa+|mm+|hmm+|โอ๊?ะ?|อา+|เย้?|ลา+|นา+|อู+|โอ+)[\W_]*)+$",
    re.I,
)


def norm(s: str) -> str:
    return re.sub(r"[\s\.,!?'\"“”‘’()\[\]{}\-–—:;…~*/\_&]+", "", s.lower())  # keep Thai vowel/tone marks


def overlap(a: str, b: str) -> bool:
    """True if two normalised lines are the same or share one long block (a repeated line with a tail)."""
    if a == b:
        return True
    m = min(len(a), len(b))
    if m < 8:
        return False
    return SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size >= max(10, 0.6 * m)


def in_used(n: str, used) -> bool:
    return n in used or any(overlap(n, u) for u in used)


def clean_title(title: str) -> str:
    return re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()


def parse_stanzas(lyrics: str) -> List[List[str]]:
    out: List[List[str]] = []
    for block in re.split(r"\n\s*\n", lyrics.replace("\r\n", "\n").strip()):
        lines = [l.strip() for l in block.split("\n") if l.strip() and not TAG_RE.match(l)]
        if lines:
            out.append(lines)
    return out


def _key(st: List[str]) -> frozenset:
    return frozenset(norm(l) for l in st if norm(l))


def _sim(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _adlib_heavy(st: List[str]) -> bool:
    ad = sum(1 for l in st if ADLIB_RE.match(l.strip()))
    uniq = len({norm(l) for l in st})
    return ad / len(st) >= 0.5 or uniq / len(st) < 0.5


def _has_title(st: List[str], title: str) -> bool:
    t = norm(clean_title(title))
    return bool(t) and t in norm("".join(st))


def _fits(st: List[str]) -> bool:
    return len(st) >= 2 and sum(len(l) for l in st) >= MIN_CHARS and not _adlib_heavy(st)


def segment(lyrics: str, title: str = "", known_hook: Optional[str] = None) -> Dict:
    """Return {easy, medium, hard, stats}. Each level is {label, lines} or None."""
    stanzas = parse_stanzas(lyrics or "")
    res: Dict = {"easy": None, "medium": None, "hard": None}
    if len(stanzas) < 2:
        res["stats"] = {"stanzas": len(stanzas), "reason": "too-few-stanzas"}
        return res

    # cluster near-identical stanzas (a chorus repeats with small changes)
    clusters: List[Dict] = []
    for i, st in enumerate(stanzas):
        k = _key(st)
        for c in clusters:
            if _sim(k, c["key"]) >= 0.6:
                c["idx"].append(i)
                break
        else:
            clusters.append({"key": k, "idx": [i]})

    # chorus = biggest repeated cluster; tie -> longer stanza
    rep = [c for c in clusters if len(c["idx"]) >= 2 and _fits(stanzas[c["idx"][0]])]
    chorus_idx: set = set()
    chorus_lines: set = set()
    if rep:
        best = max(rep, key=lambda c: (len(c["idx"]), len(stanzas[c["idx"][0]])))
        chorus_idx = set(best["idx"])
        chorus_lines = set().union(*[_key(stanzas[i]) for i in chorus_idx])
        base = min((stanzas[i] for i in chorus_idx), key=len)  # shortest variant = cleanest hook
        res["easy"] = {"label": "chorus", "lines": base[:MAX_LINES]}
    elif known_hook:
        hook = [l.strip() for l in re.split(r"\n| / ", known_hook) if l.strip()]
        if len(hook) >= 2:
            chorus_lines = {norm(l) for l in hook if norm(l)}
            res["easy"] = {"label": "chorus", "lines": hook[:MAX_LINES]}

    used = set(chorus_lines)
    cands = []
    for i, st in enumerate(stanzas):
        if i in chorus_idx or not _fits(st):
            continue
        k = _key(st)
        if used and _sim(k, frozenset(used)) >= 0.5:
            continue
        keep, got = [], set()
        for l in st:  # drop lines the chorus already uses and repeated scat lines inside the stanza
            n = norm(l)
            if not in_used(n, used) and not in_used(n, got):
                keep.append(l)
                got.add(n)
        if len(keep) >= 2 and _fits(keep):
            cands.append((i, keep))
    seen, uniq = set(), []
    for i, st in cands:
        k = _key(st)
        if k in seen:
            continue
        seen.add(k)
        uniq.append((i, st))
    free = [c for c in uniq if not _has_title(c[1], title)]  # prefer title-free stanzas
    withtitle = [c for c in uniq if _has_title(c[1], title)]
    ordered = free + withtitle

    def take(label: str, c) -> Dict:
        for l in c[1][:MAX_LINES]:
            used.add(norm(l))
        return {"label": label, "lines": c[1][:MAX_LINES]}

    if ordered:
        first = min(ordered, key=lambda c: (c in withtitle, c[0]))
        res["medium"] = take("verse", first)
        rest = []
        for c in ordered:
            if c is first:
                continue
            keep = [l for l in c[1] if not in_used(norm(l), used)]  # re-strip lines now used by medium
            if len(keep) >= 2 and _fits(keep) and _sim(_key(keep), frozenset(used)) < 0.5:
                rest.append((c[0], keep))
        if rest:
            last = max(rest, key=lambda c: (not _has_title(c[1], title), c[0]))  # latest title-free = verse2/bridge
            res["hard"] = take("bridge" if last[0] >= len(stanzas) - 2 else "verse2", last)

    res["stats"] = {"stanzas": len(stanzas), "chorus_repeats": len(chorus_idx), "candidates": len(ordered)}
    return res


def check_disjoint(sections: Dict) -> Optional[str]:
    """Return an error string if two levels share a normalised line or a level is malformed."""
    seen: Dict[str, str] = {}
    for lv in ("easy", "medium", "hard"):
        s = sections.get(lv)
        if not s:
            continue
        if not s.get("lines") or not (1 <= len(s["lines"]) <= MAX_LINES):
            return f"{lv}: lines must be 1..{MAX_LINES}"
        for l in s["lines"]:
            n = norm(l)
            for o, olv in seen.items():
                if olv != lv and overlap(n, o):
                    return f"line shared by {olv} and {lv}: {l!r}"
            seen[n] = lv
    return None

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Music_MasterData cleanup: canonical artist names (feat -> featured_artists),
title gloss/version suffix stripping, cross-source duplicate merge, tag regeneration.
Usage: python tools/fix_music_dedupe_tags.py [--apply]"""
import json, os, re, sys, shutil, unicodedata, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(ROOT, "data", "Music_MasterData.json")
XL = os.path.join(ROOT, "data", "Music_MasterData.xlsx")
APPLY = "--apply" in sys.argv

ALIAS = {
    'เบิร์ด ธงไชย': 'Bird Thongchai', 'ป๊อบ ปองกูล': 'Pop Pongkool', 'ดา เอ็นโดรฟิน': 'Da Endorphine',
    'นิว จิ๋ว': 'New Jiew', 'อ๊อฟ ปองศักดิ์': 'Aof Pongsak', 'ทาทา ยัง': 'Tata Young', 'ไอซ์ ศรัณยู': 'Ice Sarunyu',
    'พงษ์สิทธิ์ คำภีร์': 'Pongsit Kampee', 'คาราบาว': 'Carabao', 'มาลีฮวนน่า': 'Maleehuana', 'บอย Peacemaker': 'Boy Peacemaker',
    'ต่าย อรทัย': 'Tai Orathai', 'TAITOSMITH': 'TaitosmitH', 'THE TOYS': 'The TOYS', 'URBOYTJ': 'UrboyTJ',
    'JOEY PHUWASIT': 'Joey Phuwasit',
}
FEAT = re.compile(r'\s*[\(\[]\s*(?:feat\.?|ft\.?|featuring)\s+(.*?)[\)\]]\s*$', re.I)


def split_artist(a):
    feats = []
    m = FEAT.search(a)
    if m:
        feats = [ALIAS.get(x.strip(), x.strip()) for x in re.split(r'\s*(?:,|&)\s*', m.group(1)) if x.strip()]
        a = a[:m.start()].strip()
    return ALIAS.get(a, a), feats


def norm(s):
    s = unicodedata.normalize('NFKC', s).lower()
    return re.sub(r'[^0-9a-z฀-๿가-힯]+', '', s)


KEEP_PAREN = {'ฉันเป็นทะเล (ไม่ใช่เขา)', 'ถ้าเขาจะรัก (ยืนเฉยๆเขาก็รัก)', 'ต่อหน้าฉัน (เธอทำอย่างนั้นได้อย่างไร)'}
LATIN_RE = re.compile(r"[A-Za-z0-9 ,'’.?!:&\"_~+/*-]+")


def has_thai(s):
    return re.search(r'[฀-๿]', s) is not None


def clean_title(t):
    if t in KEEP_PAREN:
        return t
    t = re.sub(r'\s*[\(\[]\s*(?:feat\.?|ft\.?)\s[^\)\]]*[\)\]]', '', t, flags=re.I)
    while True:
        m = re.search(r'\s+[\(\[]([^\(\)\[\]]*)[\)\]]\s*$', t)
        if not m:
            break
        inner, main = m.group(1), t[:m.start()].strip()
        if not main:
            break
        latin = LATIN_RE.fullmatch(inner) is not None
        if (has_thai(main) and latin) or (not has_thai(main) and not latin) or inner == 'ไม่ใช่ผู้วิเศษ' \
                or re.search(r'from |เพลง|ประกอบ|version|reproduced|ซนซน|live|session', inner, re.I):
            t = main
        else:
            break
    return re.sub(r'\s+', ' ', t).strip()


def src(r):
    if 'num' in r:
        return 'c'
    if r['track_id'].startswith('track_expanded'):
        return 'e'
    return 't' if r['track_id'].startswith('track_') else 'i'


PREC = {'c': 0, 'e': 1, 't': 1, 'i': 2}
MANUAL_KEY = {'itunes_1771105935': ('rosebrunomars', 'apt'), 'track_curated_352': ('rosebrunomars', 'apt')}


def era(y):
    return '80s' if y < 1990 else '90s' if y < 2000 else '2000s' if y < 2010 else '2010s' if y < 2020 else '2020s'


def build_tags(r):
    t = []
    f = r['fame_tier']
    if f == 'mega-hit':
        t += ['easy-diff', 'mega-hit']
    elif f == 'popular':
        t += ['medium-diff', 'popular']
    if r['stem_status'] == 'dsp-ready':
        t += ['mode-audio-snippet', 'mode-distorted', 'mode-pixel-cover', 'mode-stem', 'music']
    t.append('mode-classic-audio')
    if r['is_verified'] and r['lyrics_hook']:
        t.append('mode-tts')
    if r['language'] == 'th' and r.get('translated_lyrics'):
        t.append('mode-cross-translate')
    elif r['language'] == 'en' and r.get('translated_lyrics') and 'mode-cross-translate' in r['_oldtags']:
        t.append('mode-cross-translate')
    if 'curated-408' in r['_oldtags']:
        t.append('curated-408')
    if r.get('lyric_sections'):
        t.append('lyric-sections')
    t += [r['genre'], r['artist_type'], r['vocal_gender'], r['era_tag'], 'lang-' + r['language']]
    return sorted(set(t))


def main():
    d = json.load(open(JS, encoding='utf-8'))
    n0 = len(d)
    stats = collections.Counter()
    for r in d:
        r['_oldtags'] = list(r['tags'])
        a, f = split_artist(r['artist'])
        if a != r['artist'] or f:
            stats['artist_changed'] += 1
        r['artist'] = a
        if f:
            r['featured_artists'] = f
        t = clean_title(r['title'])
        if t != r['title']:
            stats['title_changed'] += 1
            if r.get('raw_title') in (None, '', r['title']):
                r['raw_title'] = r['title']
            r['title'] = t
    groups = collections.defaultdict(list)
    for r in d:
        k = MANUAL_KEY.get(r['track_id']) or (norm(r['artist']).replace('daendorphine', 'endorphine'), norm(r['title']))
        groups[k].append(r)
    sil = [r for r in d if norm(r['title']) == 'leavethedooropen' and norm(r['artist']) in ('silksonic', 'brunomars')]
    if len(sil) > 1:
        for r in sil:
            groups.pop((norm(r['artist']), 'leavethedooropen'), None)
        groups[('silksonic', 'leavethedooropen')] = sil
    drop, merged = set(), []
    special = {('rosebrunomars', 'apt'), ('silksonic', 'leavethedooropen')}
    for k, v in groups.items():
        if len(v) < 2:
            continue
        v.sort(key=lambda x: (x['lyrics_status'] == 'missing', PREC[src(x)], x['release_year']))
        keep, rest = v[0], v[1:]
        itu = next((x for x in v if src(x) == 'i'), None)
        if itu is not None and itu is not keep and keep['artist'] != itu['artist'] and k not in special:
            keep['artist'] = itu['artist']
            keep['artist_type'], keep['vocal_gender'] = itu['artist_type'], itu['vocal_gender']
        for x in rest:
            for ft in x.get('featured_artists', []):
                if ft not in keep.get('featured_artists', []) and ft != keep['artist']:
                    keep.setdefault('featured_artists', []).append(ft)
            if not keep.get('lyric_sections') and x.get('lyric_sections'):
                keep['lyric_sections'] = x['lyric_sections']
            if 'curated-408' in x['_oldtags'] and 'curated-408' not in keep['_oldtags']:
                keep['_oldtags'].append('curated-408')
            drop.add(x['track_id'])
        merged.append((keep, rest))
    d = [r for r in d if r['track_id'] not in drop]
    by = collections.defaultdict(list)
    for r in d:
        by[r['artist']].append(r)
    for a, v in by.items():
        c = collections.Counter(x['artist_type'] for x in v)
        if len(c) > 1:
            maj = c.most_common(1)[0][0]
            for x in v:
                if x['artist_type'] != maj:
                    stats['artist_type_fixed'] += 1
                    x['artist_type'] = maj
    for r in d:
        r['era_tag'] = era(r['release_year'])
        old = sorted(set(r['_oldtags']))
        r['tags'] = build_tags(r)
        if r['tags'] != old:
            stats['tags_changed'] += 1
        del r['_oldtags']
    print('records', n0, '->', len(d), '| dropped', len(drop), '| groups', len(merged))
    print(dict(stats))
    for keep, rest in merged:
        print('  keep', keep['track_id'], '|', keep['artist'], '-', keep['title'], '<= drop', [x['track_id'] for x in rest])
    if APPLY:
        bk = os.path.join(ROOT, 'data', 'backups', 'Music_MasterData.backup_pre_dedupe.json')
        if not os.path.exists(bk):
            shutil.copy(JS, bk)
        with open(JS, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        import pandas as pd
        rows = []
        for r in d:
            x = dict(r)
            x['tags'] = ', '.join(x['tags'])
            if 'featured_artists' in x:
                x['featured_artists'] = ', '.join(x['featured_artists'])
            if isinstance(x.get('lyric_sections'), (dict, list)):
                x['lyric_sections'] = json.dumps(x['lyric_sections'], ensure_ascii=False)
            rows.append(x)
        pd.DataFrame(rows).to_excel(XL, index=False, engine='openpyxl')
        print('written')


main()

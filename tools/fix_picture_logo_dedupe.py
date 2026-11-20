#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Picture + Logo master cleanup: remove duplicate subjects, de-conflict aliases, fix categories / display names.
Usage: python tools/fix_picture_logo_dedupe.py [--apply]"""
import json, os, re, sys, shutil, unicodedata, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
D = lambda f: os.path.join(ROOT, "data", f)


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).lower()
    return re.sub(r'[^0-9a-z฀-๿]+', '', s)


def split_al(s):
    return [x.strip() for x in str(s or '').split(',') if x.strip()]


# ---------------- PICTURE ----------------
PIC_DROP = {  # dropped id -> keeper id (same subject)
    'pic_celeb_001': 'pic_kpop_031', 'pic_celeb_004': 'pic_celeb_033', 'pic_celeb_015': 'pic_celeb_034',
    'pic_celeb_018': 'pic_celeb_045', 'pic_celeb_019': 'pic_celeb_043', 'pic_celeb_023': 'pic_celeb_044',
    'pic_movie_030': 'pic_anime_032', 'pic_animal_012': 'pic_animal_034', 'pic_animal_026': 'pic_animal_035',
    'pic_animal_005': 'pic_animal_031', 'pic_item_005': 'pic_item_059', 'pic_food_002': 'pic_food_031',
}


def fix_picture():
    p = json.load(open(D('Picture_MasterData.json'), encoding='utf-8'))
    byid = {r['image_id']: r for r in p}
    all_al = collections.defaultdict(set)
    for r in p:
        for a in split_al(r['accept_aliases']):
            all_al[norm(a)].add(r['image_id'])
    removed = []
    for dropped, keeper in PIC_DROP.items():
        dr, kr = byid[dropped], byid[keeper]
        have = {norm(a) for a in split_al(kr['accept_aliases'])} | {norm(kr['answer_name'])}
        add = []
        for a in split_al(dr['accept_aliases']):
            n = norm(a)
            if n and n not in have and all_al[n] <= {dropped, keeper}:
                add.append(a); have.add(n)
        if add:
            kr['accept_aliases'] = kr['accept_aliases'] + ', ' + ', '.join(add)
        removed.append(dr)
    p = [r for r in p if r['image_id'] not in PIC_DROP]
    # remaining shared aliases: keep only where it matches that record's own answer name
    sh = collections.defaultdict(list)
    for r in p:
        for a in split_al(r['accept_aliases']):
            if norm(a):
                sh[norm(a)].append(r)
    fixed = 0
    for n, rs in sh.items():
        if len({r['image_id'] for r in rs}) < 2:
            continue
        owners = [r for r in rs if n in norm(r['answer_name'])]
        owner_ids = {r['image_id'] for r in owners}
        for r in rs:
            if len(owner_ids) == 1 and r['image_id'] in owner_ids:
                continue
            if r['image_id'] == 'pic_anime_033' and n in ('pikachu', 'ปิกาจู'):
                continue
            new = [a for a in split_al(r['accept_aliases']) if norm(a) != n]
            if new != split_al(r['accept_aliases']):
                r['accept_aliases'] = ', '.join(new); fixed += 1
    # reconstruct pass: report leftovers
    left = collections.defaultdict(set)
    for r in p:
        for a in split_al(r['accept_aliases']):
            if norm(a):
                left[norm(a)].add(r['image_id'])
    leftover = {k: sorted(v) for k, v in left.items() if len(v) > 1}
    print('PICTURE', len(byid), '->', len(p), '| alias edits', fixed, '| leftover shared aliases', leftover)
    return p, removed


def write_picture(p, removed):
    import openpyxl
    shutil.copy(D('Picture_MasterData.json'), D('backups/Picture_MasterData.backup_pre_dedupe.json')) if not os.path.exists(D('backups/Picture_MasterData.backup_pre_dedupe.json')) else None
    json.dump(p, open(D('Picture_MasterData.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    wb = openpyxl.load_workbook(D('Picture_MasterData.xlsx'))
    ws = wb['Picture_Reveal']
    hdr = [c.value for c in ws[1]]
    ws.delete_rows(2, ws.max_row)
    for r in p:
        ws.append([r.get(h) for h in hdr])
    cs = wb['Category_Summary']
    cnt = collections.Counter(r['category'] for r in p)
    for row in cs.iter_rows(min_row=2):
        c = row[0].value
        ids = sorted(r['image_id'] for r in p if r['category'] == c)
        row[1].value = cnt[c]
        row[2].value = f'{ids[0]} - {ids[-1]}'
    wb.save(D('Picture_MasterData.xlsx'))
    rp = D('expansion/master_removed_picture.json')
    old = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else []
    if isinstance(old, list):
        have = {x.get('image_id') for x in old if isinstance(x, dict)}
        old += [dict(r, removed_reason='duplicate subject -> ' + PIC_DROP[r['image_id']]) for r in removed if r['image_id'] not in have]
        json.dump(old, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# ---------------- LOGO ----------------
LOGO_DROP = {'LOGO_277': 'LOGO_551'}  # Magyar Suzuki (subsidiary) -> Suzuki
LOGO_RENAME = {  # id -> display brand_name (old name kept as alias)
    'LOGO_835': 'Crocs', 'LOGO_757': 'Fila', 'LOGO_778': 'The North Face', 'LOGO_780': 'Rakuten', 'LOGO_560': 'Philips',
    'LOGO_241': 'ttb', 'LOGO_498': 'NASA', 'LOGO_566': 'Oracle', 'LOGO_625': 'Sharp', 'LOGO_551': 'Suzuki',
    'LOGO_745': 'Gap', 'LOGO_788': 'McLaren', 'LOGO_584': 'Aston Martin', 'LOGO_790': 'Hino', 'LOGO_834': 'Nissin',
    'LOGO_506': 'BBC', 'LOGO_522': 'NBA', 'LOGO_589': 'Bosch', 'LOGO_727': 'Zoom', 'LOGO_692': 'Allianz',
}
LOGO_CAT = {
    'LOGO_498': 'Government', 'LOGO_519': 'Tech', 'LOGO_782': 'Automotive', 'LOGO_717': 'Energy', 'LOGO_687': 'Conglomerate',
    'LOGO_248': 'Media', 'LOGO_598': 'Conglomerate', 'LOGO_514': 'Entertainment', 'LOGO_741': 'Fashion',
    'LOGO_423': 'Insurance', 'LOGO_692': 'Insurance', 'LOGO_726': 'Insurance', 'LOGO_704': 'Bank',
}
LOGO_TH = {
    'LOGO_614': 'เบนต์ลีย์', 'LOGO_663': 'พิเรลลี', 'LOGO_680': 'เรียลมี', 'LOGO_682': 'เบอร์เบอร์รี', 'LOGO_687': 'ทาทา กรุ๊ป',
    'LOGO_715': 'สวารอฟสกี', 'LOGO_717': 'ปิโตรนาส', 'LOGO_741': 'ไซโก', 'LOGO_745': 'แก๊ป', 'LOGO_746': 'ชีอิน',
    'LOGO_748': 'แท็ก ฮอยเออร์', 'LOGO_758': 'แวนส์', 'LOGO_778': 'เดอะ นอร์ธ เฟซ', 'LOGO_782': 'โรลส์-รอยซ์',
    'LOGO_816': 'เกสส์', 'LOGO_829': 'เมย์เบลลีน', 'LOGO_830': 'ลังโคม', 'LOGO_835': 'ครอคส์',
}


def fix_logo():
    L = json.load(open(D('Logo_MasterData.json'), encoding='utf-8'))
    ids = {r['id'] for r in L}
    st = collections.Counter()
    for r in L:
        if r['id'] in LOGO_RENAME:
            old = r['brand_name']
            new = LOGO_RENAME[r['id']]
            if old != new:
                al = split_al(r.get('accept_aliases'))
                for x in [old, new]:
                    if norm(x) not in {norm(a) for a in al}:
                        al.append(x)
                r['accept_aliases'] = ', '.join(al)
                r['brand_name'] = new; st['renamed'] += 1
        if r['id'] in LOGO_CAT and r['category'] != LOGO_CAT[r['id']]:
            r['category'] = LOGO_CAT[r['id']]; st['category'] += 1
        if r['id'] in LOGO_TH and not r.get('name_th'):
            r['name_th'] = LOGO_TH[r['id']]
            r['name_th_source'] = 'manual'
            al = split_al(r.get('accept_aliases'))
            if norm(LOGO_TH[r['id']]) not in {norm(a) for a in al}:
                al.append(LOGO_TH[r['id']])
            r['accept_aliases'] = ', '.join(al); st['name_th'] += 1
    # Magyar Suzuki alias -> keeper
    out = [r for r in L if r['id'] not in LOGO_DROP]
    print('LOGO', len(L), '->', len(out), dict(st))
    return out, [r for r in L if r['id'] in LOGO_DROP]


def write_logo(L, removed):
    import openpyxl
    bk = D('backups/Logo_MasterData.backup_pre_dedupe.json')
    if not os.path.exists(bk):
        shutil.copy(D('Logo_MasterData.json'), bk)
    json.dump(L, open(D('Logo_MasterData.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    wb = openpyxl.load_workbook(D('Logo_MasterData.xlsx'))
    ws = wb.active
    hdr = [c.value for c in ws[1]]
    ws.delete_rows(2, ws.max_row)
    for r in L:
        row = []
        for h in hdr:
            v = r.get(h)
            if h == 'zoom_config' and isinstance(v, dict):
                v = json.dumps(v)
            row.append(v)
        ws.append(row)
    wb.save(D('Logo_MasterData.xlsx'))
    rp = D('expansion/master_removed_logo.json')
    old = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else []
    if isinstance(old, list):
        have = {x.get('id') for x in old if isinstance(x, dict)}
        old += [dict(r, removed_reason='duplicate -> ' + LOGO_DROP[r['id']]) for r in removed if r['id'] not in have]
        json.dump(old, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


p, prem = fix_picture()
L, lrem = fix_logo()
if APPLY:
    write_picture(p, prem)
    write_logo(L, lrem)
    print('written')

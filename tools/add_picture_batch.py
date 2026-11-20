# -*- coding: utf-8 -*-
"""Merge reviewed picture candidates (data/expansion/picture_new_all.json) into Picture_MasterData:
fix names/aliases, add Thai hints, assign ids, download images to lenlearn-web/public/img/new/picture/, sync json+xlsx."""
import json, os, re, sys, io, time, shutil, unicodedata, urllib.request, urllib.error, collections
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAND = json.load(open('data/expansion/picture_new_all.json', encoding='utf-8'))
NAME = {  # index -> (answer_name, aliases)
    12: ("นกแก้ว (Parrot)", "นกแก้ว, parrot, นกแก้วมาคอว์, macaw"),
    14: ("หมีหมา (Sun bear)", "หมีหมา, sun bear, หมีมลายู, Helarctos malayanus"),
    17: ("แมนนาที (Manatee)", "แมนนาที, manatee, วัวทะเล, sea cow"),
    19: ("นกกระเต็น (Kingfisher)", "นกกระเต็น, kingfisher, นกกระเต็นน้อย"),
    20: ("เต่าทอง (Ladybug)", "เต่าทอง, ladybug, ladybird, ด้วงเต่า, ด้วงเต่าลาย"),
    23: ("เฮดจ์ฮอก (Hedgehog)", "เฮดจ์ฮอก, hedgehog, เม่นแคระ"),
    25: ("แมนดริล (Mandrill)", "แมนดริล, mandrill, ลิงแมนดริล"),
}
HINT = [
    "นักเขียนการ์ตูนชาวญี่ปุ่นผู้สร้างตำนานการ์ตูนอวกาศ เรือรบอวกาศและรถไฟสายดาว",
    "นักเขียนมังงะชาวญี่ปุ่นผู้สร้างหุ่นยนต์ยักษ์ที่นักบินเข้าไปควบคุมจากศีรษะ และปีศาจหนุ่มผู้พิทักษ์มนุษย์",
    "ของเล่นพวงกุญแจรูปไข่จากบริษัทญี่ปุ่นช่วงทศวรรษ 1990 ที่ผู้เล่นต้องคอยป้อนอาหารและเลี้ยงสัตว์เลี้ยงเสมือน",
    "วงดนตรีเพื่อชีวิตระดับตำนานของไทย ก่อตั้งโดยนักศึกษาเมื่อปี 2523 นำโดยแอ๊ด",
    "แร็ปเปอร์และนักร้องชาวไทยที่เดบิวต์ในวงบอยกรุ๊ปเกาหลีค่าย JYP",
    "นักดนตรี นักแสดง และผู้กำกับชาวไทย เริ่มต้นเป็นมือกีตาร์ของวงอินดี้ร็อก",
    "นักร้องและนักแสดงชาวไทยที่โด่งดังจากรายการเรียลลิตี้ประกวดร้องเพลงซีซันแรก",
    "ภาพยนตร์ไซไฟปี 1982 กำกับโดยสตีเวน สปีลเบิร์ก เด็กชายผู้ผูกมิตรกับสิ่งมีชีวิตต่างดาวตัวน้อยที่หลงโลก",
    "นักแสดงตลกชาวอังกฤษยุคหนังเงียบ ผู้สร้างตัวละครจรจัดหนวดแปรงสีฟัน สวมหมวกทรงกลมและถือไม้เท้า",
    "ลิงไม่มีหางตัวใหญ่ที่สุดในโลก กินพืชเป็นหลัก อาศัยในป่าดิบแอฟริกา ชอบตีอกตัวเอง",
    "ลิงไม่มีหางที่มีสติปัญญาสูง ใช้เครื่องมือได้และมีดีเอ็นเอใกล้เคียงมนุษย์ที่สุด",
    "สัตว์กีบเดี่ยวที่มนุษย์เลี้ยงไว้ขี่และใช้งานมานับพันปี มีแผงคอยาวและควบด้วยความเร็วสูง",
    "นกปากโค้งแข็งแรงมีขนสีสดใส หลายชนิดเลียนเสียงคนพูดได้",
    "สัตว์ฟันแทะตัวเล็กยอดนิยมเลี้ยงเป็นสัตว์เลี้ยง ชอบเก็บอาหารไว้ในกระพุ้งแก้มและวิ่งในวงล้อ",
    "หมีที่เล็กที่สุดในโลก อาศัยในป่าเขตร้อนเอเชียตะวันออกเฉียงใต้ มีลายครึ่งวงกลมสีส้มที่หน้าอก ลิ้นยาวไว้ดูดน้ำผึ้ง",
    "ลิงไม่มีหางแขนยาว ชอบโหนห้อยตามกิ่งไม้ ส่งเสียงร้องก้องป่าเป็นเอกลักษณ์",
    "สัตว์เลี้ยงลูกด้วยนมในทะเลที่กินหญ้าทะเล หางเป็นแฉกคล้ายหางโลมา เชื่อกันว่าเป็นต้นเรื่องเงือก",
    "สัตว์ทะเลเลี้ยงลูกด้วยนมตัวอ้วนกลม หางเป็นพายแบน กินพืชน้ำ ได้ชื่อว่าวัวทะเล",
    "นกปากใหญ่โค้งลง มีโหนกบนปาก ตัวผู้ปิดปากโพรงรังเพื่อขังตัวเมียไว้ฟักไข่",
    "นกตัวเล็กสีสดใส ปากแหลมยาว เกาะกิ่งไม้ริมน้ำแล้วพุ่งลงจับปลา",
    "แมลงปีกแข็งตัวกลมสีแดงมีจุดดำ กินเพลี้ยอ่อนเป็นอาหาร ถือเป็นแมลงนำโชค",
    "แมวป่าขนาดกลางที่มีขนกระจุกที่ปลายหู หางสั้นกุด อาศัยในป่าหนาวเหนือ",
    "สุนัขจิ้งจอกตัวจิ๋วแห่งทะเลทรายซาฮารา หูใหญ่โตผิดส่วนไว้ระบายความร้อน",
    "สัตว์กินแมลงตัวกลมมีหนามแหลมเต็มหลัง ม้วนตัวเป็นลูกบอลเมื่อตกใจ",
    "สัตว์เลี้ยงลูกด้วยนมในทะเลที่มีใบหู ใช้ครีบหน้าพยุงตัวเดินบนบกได้ ชอบแสดงโชว์เล่นลูกบอล",
    "ลิงตัวใหญ่แห่งแอฟริกากลาง ใบหน้ามีสีแดงและน้ำเงินสดใสที่สุดชนิดหนึ่งในโลก",
    "สุนัขสายพันธุ์ญี่ปุ่นขนาดเล็กถึงกลาง หน้าเหมือนจิ้งจอก หางม้วนกลมและโด่งดังเป็นมีมในโลกออนไลน์",
    "ผู้กำกับอนิเมะชาวญี่ปุ่น เจ้าของผลงานแนวไซเบอร์พังก์ที่เล่าถึงจิตวิญญาณในร่างหุ่นยนต์",
    "ศิลปินร่วมสมัยชาวญี่ปุ่น ผู้ก่อตั้งศิลปะแนวซูเปอร์แฟลต ผสมศิลปะชั้นสูงกับวัฒนธรรมการ์ตูนและสินค้าแฟชั่น",
    "ศิลปินภาพประกอบชาวญี่ปุ่น ผู้ออกแบบตัวละครด้วยภาพวาดสไตล์แฟนตาซีให้กับเกมบทบาทสมมติชื่อดัง",
    "ผู้กำกับอนิเมะชาวญี่ปุ่นผู้สร้างแฟรนไชส์หุ่นยนต์ยักษ์ที่นักบินเป็นทหารในสงครามอวกาศ",
    "ตู้หยอดเหรียญหมุนแคปซูลของเล่นสุ่มในญี่ปุ่น ตั้งชื่อตามเสียงหมุนและเสียงตกของแคปซูล",
    "นักแสดงชาวอังกฤษผู้รับบทพ่อมดหนุ่มผมดำสวมแว่นกลมครบทั้งแปดภาค",
    "นักแสดงหนุ่มชาวอังกฤษผู้รับบทฮีโร่ไต่กำแพงพ่นใยในจักรวาลมาร์เวลยุคใหม่",
    "นักแสดงชาวออสเตรเลียผู้รับบทเทพเจ้าสายฟ้าถือค้อนในจักรวาลมาร์เวล",
    "นักแสดงชาวอเมริกันผู้รับบทซูเปอร์โซลเจอร์ถือโล่ในจักรวาลมาร์เวล",
    "นักแสดงชาวอังกฤษผู้รับบทมนุษย์เหล็กจากดาวคริปตันในจักรวาลดีซี และนักล่าอสูรผมขาวในซีรีส์แฟนตาซี",
    "นักแสดงและอดีตนางงามชาวอิสราเอลผู้รับบทเจ้าหญิงนักรบอเมซอนในจักรวาลดีซี",
    "นักแสดงตลกชาวแคนาดา-อเมริกัน ชื่อดังจากการแสดงสีหน้าท่าทางล้นเกินเป็นเอกลักษณ์ และรับบทชายหน้ากากสีเขียว",
    "นักเพาะกายผันตัวเป็นนักแสดงและอดีตผู้ว่าการรัฐแคลิฟอร์เนีย ผู้รับบทหุ่นยนต์สังหารที่มีวลีเด็ด ฉันจะกลับมา",
    "นักแสดงอเมริกันผู้รับบทนักบินกวนโลกในกาแล็กซีไกลโพ้น และนักโบราณคดีสวมหมวกปีกกว้างที่ถือแส้",
    "นักแสดงอเมริกันผิวสีผู้รับบทผู้อำนวยการองค์กรลับปิดตาข้างเดียวในจักรวาลมาร์เวล",
    "อดีตนักมวยปล้ำอาชีพจากค่าย WWE ที่ผันตัวเป็นนักแสดงแอ็กชันค่าตัวสูงสุดคนหนึ่งของฮอลลีวูด",
    "นักแสดงชาวอังกฤษอดีตนักกระโดดน้ำทีมชาติ ผู้รับบทนักบู๊หัวโล้นสุดโหดในหนังแอ็กชัน",
    "นักแสดงอเมริกันเสียงทุ้มหัวโล้น ผู้รับบทหัวหน้าแก๊งแข่งรถผู้รักครอบครัวในแฟรนไชส์ซิ่งชื่อดัง",
    "นักแสดงหญิงชาวมาเลเซีย ผู้ผ่านงานบู๊ฮ่องกงและคว้าออสการ์นำหญิงจากหนังมัลติเวิร์ส",
    "ผู้กำกับชาวเกาหลีใต้ ผู้สร้างภาพยนตร์ชนชั้นที่คว้าออสการ์ภาพยนตร์ยอดเยี่ยมเป็นเรื่องแรกของภาษาที่ไม่ใช่อังกฤษ",
    "นักแสดง นักร้อง นางแบบ และนักธุรกิจสาวชาวไทย โด่งดังจากบท Sam ในซีรีส์ Gap The Series",
    "นักแสดงและนักร้องสาวไทย-อังกฤษ ที่โด่งดังจากบทนำในซีรีส์ Girl from Nowhere",
    "แร็ปเปอร์ นักร้อง นักแต่งเพลงชาวไทย ผู้ได้รับการยกย่องว่าเป็นเจ้าพ่อวงการฮิปฮอปไทย",
]
assert len(HINT) == len(CAND), (len(HINT), len(CAND))
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36'}


def norm(s):
    return re.sub(r'[^0-9a-z฀-๿]+', '', unicodedata.normalize('NFKC', str(s)).lower())


def main():
    from PIL import Image
    m = json.load(open('data/Picture_MasterData.json', encoding='utf-8'))
    prefix = {}
    nxt = {}
    for r in m:
        k, n = r['image_id'].rsplit('_', 1)
        prefix[r['category']] = k
        nxt[k] = max(nxt.get(k, 0), int(n))
    new = []
    for i, c in enumerate(CAND):
        r = dict(c)
        if i in NAME:
            r['answer_name'], r['accept_aliases'] = NAME[i]
        r['hint'] = HINT[i]
        pre = prefix[r['category']]
        nxt[pre] += 1
        r['image_id'] = f"{pre}_{nxt[pre]:03d}"
        # leak check
        names = [a.strip() for a in r['accept_aliases'].split(',') if len(a.strip()) >= 3]
        leak = [a for a in names if a.lower() in r['hint'].lower()]
        if leak:
            print('LEAK', r['image_id'], leak)
        new.append(r)

    def dl(r):
        d = 'lenlearn-web/public/img/new/picture'
        os.makedirs(d, exist_ok=True)
        u = r['image_url']
        err = ''
        for a in range(6):
            try:
                b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
                im = Image.open(io.BytesIO(b)); im.load(); im.thumbnail((1200, 1200))
                if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
                    p = f"{d}/{r['image_id']}.png"; im.convert('RGBA').save(p, optimize=True)
                    return r, f"/img/new/picture/{r['image_id']}.png"
                p = f"{d}/{r['image_id']}.jpg"; im.convert('RGB').save(p, quality=85, optimize=True)
                return r, f"/img/new/picture/{r['image_id']}.jpg"
            except urllib.error.HTTPError as e:
                err = str(e.code)
                if e.code == 429: time.sleep(6 * (a + 1)); continue
                if e.code in (403, 404): break
            except Exception as e:
                err = str(e)[:60]; time.sleep(2)
        return r, 'ERR ' + err
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(dl, new))
    ok = []
    for r, u in res:
        if u.startswith('ERR'):
            print('FAIL', r['image_id'], r['answer_name'], u); continue
        r['image_url'] = u
        ok.append(r)
    bk = 'data/backups/Picture_MasterData.backup_pre_addbatch.json'
    if not os.path.exists(bk):
        shutil.copy('data/Picture_MasterData.json', bk)
    m += ok
    json.dump(m, open('data/Picture_MasterData.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    import openpyxl
    wb = openpyxl.load_workbook('data/Picture_MasterData.xlsx')
    ws = wb['Picture_Reveal']
    hdr = [c.value for c in ws[1]]
    ws.delete_rows(2, ws.max_row)
    for r in m:
        ws.append([r.get(h) for h in hdr])
    cs = wb['Category_Summary']
    cnt = collections.Counter(r['category'] for r in m)
    for row in cs.iter_rows(min_row=2):
        ids = sorted(r['image_id'] for r in m if r['category'] == row[0].value)
        row[1].value = cnt[row[0].value]
        row[2].value = f'{ids[0]} - {ids[-1]}'
    wb.save('data/Picture_MasterData.xlsx')
    print('added', len(ok), dict(cnt))


main()

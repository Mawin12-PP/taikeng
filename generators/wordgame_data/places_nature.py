# -*- coding: utf-8 -*-
"""
Places & Buildings (40 words) and Nature & Weather (40 words)
Total: 80 words (Length: 4-10 letters, Level: Basic / Intermediate)
Rules:
- word in ALL CAPS
- length between 4 and 10
- hint_th must NOT contain translation_th
"""

PLACES_NATURE_DATA = [
    # ==================== PLACES & BUILDINGS (40 words) ====================
    {
        "word": "SCHOOL",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงเรียน",
        "hint_en": "An institution for educating children with classrooms and playgrounds.",
        "hint_th": "สถานที่ซึ่งเด็กๆ สวมเครื่องแบบไปเข้าแถวเคารพธงชาติและเข้าชั้นเรียน"
    },
    {
        "word": "HOSPITAL",
        "length": 8,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงพยาบาล",
        "hint_en": "An institution providing medical treatment and nursing care for sick people.",
        "hint_th": "สถานพยาบาลขนาดใหญ่ที่มีเตียงคนไข้ ห้องผ่าตัด และรถพยาบาลไซเรนเข้าออกตลอด 24 ชม."
    },
    {
        "word": "LIBRARY",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "ห้องสมุด",
        "hint_en": "A quiet building containing collections of books and periodicals for reading.",
        "hint_th": "สถานที่เงียบสงบ มีชั้นวางตำรานับหมื่นเล่มให้ยืมอ่านและค้นคว้าความรู้"
    },
    {
        "word": "MUSEUM",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "พิพิธภัณฑ์",
        "hint_en": "A building where historical, scientific, or artistic objects are exhibited.",
        "hint_th": "อาคารจัดแสดงโบราณวัตถุ โครงกระดูกไดโนเสาร์ และสมบัติล้ำค่าทางประวัติศาสตร์"
    },
    {
        "word": "AIRPORT",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สนามบิน",
        "hint_en": "A complex with runways and terminals for passenger aircraft to take off and land.",
        "hint_th": "ท่าเทียบอากาศยานขนาดใหญ่ มีทางวิ่งรันเวย์ หอบังคับการบิน และสายพานรับกระเป๋าเดินทาง"
    },
    {
        "word": "STATION",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สถานีรถไฟ",
        "hint_en": "A regular stopping place along a rail route with passenger platforms.",
        "hint_th": "จุดจอดรับส่งผู้โดยสารตามแนวรางเหล็ก มีชานชาลาและตารางเวลาขบวนรถเทียบท่า"
    },
    {
        "word": "HOTEL",
        "length": 5,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงแรม",
        "hint_en": "An establishment providing paid lodging for travelers.",
        "hint_th": "ที่พักแรมชั่วคราว มีล็อบบี้ต้อนรับ คีย์การ์ดเปิดห้องนอน และพนักงานเปิดประตู"
    },
    {
        "word": "RESORT",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "รีสอร์ต",
        "hint_en": "A vacation place designed for relaxation with leisure amenities.",
        "hint_th": "ที่พักตากอากาศบรรยากาศธรรมชาติริมชายหาดหรือเชิงเขา มีสระว่ายน้ำให้พักผ่อนหย่อนใจ"
    },
    {
        "word": "TEMPLE",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "วัดวาอาราม",
        "hint_en": "A building devoted to the worship or religious ceremonies.",
        "hint_th": "ศาสนสถานที่มีโบสถ์ พระประธาน เจดีย์ และเป็นที่จำพรรษาของสงฆ์"
    },
    {
        "word": "CHURCH",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โบสถ์คริสต์",
        "hint_en": "A building used for public Christian worship with a bell tower.",
        "hint_th": "ศาสนสถานที่มีหอระฆัง ไม้กางเขน และกระจกสีสเตนกลาสสำหรับประกอบพิธีมิสซา"
    },
    {
        "word": "CASTLE",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "ปราสาท",
        "hint_en": "A large fortified medieval building with defensive towers and moat.",
        "hint_th": "ป้อมปราการหินโบราณยุคกลาง มีคูน้ำล้อมรอบและยอดหอคอยสูงของกษัตริย์ในเทพนิยาย"
    },
    {
        "word": "PALACE",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "พระราชวัง",
        "hint_en": "The grand official residence of a sovereign ruler or monarch.",
        "hint_th": "ที่ประทับอันโอ่อ่าหรูหราของพระมหากษัตริย์และพระบรมวงศานุวงศ์"
    },
    {
        "word": "FACTORY",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงงานอุตสาหกรรม",
        "hint_en": "A building or group of buildings where goods are manufactured by machines.",
        "hint_th": "สถานประกอบการที่มีปล่องควันและสายพานการผลิตสินค้าเป็นจำนวนมากด้วยเครื่องจักร"
    },
    {
        "word": "WAREHOUSE",
        "length": 9,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "โกดังเก็บสินค้า",
        "hint_en": "A large building where raw materials or manufactured goods may be stored.",
        "hint_th": "อาคารทรงโปร่งเพดานสูงสำหรับสต็อกกล่องพัสดุและลังสินค้าด้วยรถโฟล์กลิฟต์"
    },
    {
        "word": "THEATER",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงละคร",
        "hint_en": "A building designed for the performance of plays and dramatic shows.",
        "hint_th": "ห้องโถงใหญ่มีม่านกำมะหยี่สีแดง เวทีการแสดงสด และที่นั่งเรียงเป็นชั้นโค้ง"
    },
    {
        "word": "CINEMA",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "โรงภาพยนตร์",
        "hint_en": "A venue where movies are shown on a large screen for public.",
        "hint_th": "ห้องมืดติดแอร์ฉายหนังจอเงินขนาดยักษ์ มีกลิ่นป๊อปคอร์นหอมกรุ่นชวนรับประทาน"
    },
    {
        "word": "STADIUM",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สนามกีฬา",
        "hint_en": "A sports arena with tiered seating for spectators surrounding a field.",
        "hint_th": "ลานกว้างปูหญ้าล้อมรอบด้วยอัฒจันทร์จุผู้ชมเรือนหมื่นสำหรับเชียร์ฟุตบอล"
    },
    {
        "word": "MARKET",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "ตลาดสด",
        "hint_en": "A regular gathering of people for the purchase and sale of provisions.",
        "hint_th": "แหล่งรวมแผงลอยขายผักสด เนื้อปลา และของกิน มีเสียงพ่อค้าแม่ค้าต่อราคากันคึกคัก"
    },
    {
        "word": "HARBOR",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "ท่าเรือ",
        "hint_en": "A sheltered port area where watercraft can moor safely.",
        "hint_th": "เวิ้งน้ำริมฝั่งทะเลที่มีเสาผูกเรือและสะพานเทียบ สำหรับจอดเรือหลบคลื่นลม"
    },
    {
        "word": "BRIDGE",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สะพานข้าม",
        "hint_en": "A structure carrying a road or path across a river or ravine.",
        "hint_th": "สิ่งก่อสร้างทอดข้ามลำน้ำหรือหุบเหว เพื่อให้รถยนต์และผู้คนสัญจรข้ามฟาก"
    },
    {
        "word": "TUNNEL",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "อุโมงค์",
        "hint_en": "An underground or underwater passageway dug through a mountain.",
        "hint_th": "ช่องทางสัญจรที่เจาะทะลุผ่านใต้ภูเขาหรือลอดใต้ก้นแม่น้ำลึก"
    },
    {
        "word": "PRISON",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "เรือนจำ",
        "hint_en": "A secure facility for the confinement of convicted criminals.",
        "hint_th": "สถานที่คุมขังผู้กระทำความผิด มีกรงเหล็ก กำแพงสูง และรั้วลวดหนามแน่นหนา"
    },
    {
        "word": "PHARMACY",
        "length": 8,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "ร้านขายยา",
        "hint_en": "A store where medicinal drugs are prepared and dispensed.",
        "hint_th": "ร้านค้าที่มีเภสัชกรคอยจ่ายยาเม็ด ยาน้ำ และให้คำแนะนำเรื่องสุขภาพ"
    },
    {
        "word": "BAKERY",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "ร้านเบเกอรี่",
        "hint_en": "A shop where bread, cakes, and pastries are baked and sold.",
        "hint_th": "ร้านอบขนมที่มีตู้กระจกโชว์ครัวซองต์ พาย และเค้กส่งกลิ่นเนยหอมตลบอบอวล"
    },
    {
        "word": "EMBASSY",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "สถานเอกอัครราชทูต",
        "hint_en": "The official residence or offices of an ambassador in foreign country.",
        "hint_th": "ที่ทำการตัวแทนรัฐบาลต่างประเทศ สำหรับติดต่อขอวีซ่าและคุ้มครองพลเมืองในแดนไกล"
    },
    {
        "word": "COLLEGE",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "วิทยาลัย",
        "hint_en": "An educational institution or establishment providing higher education.",
        "hint_th": "สถาบันการศึกษาระดับอุดมศึกษาเปิดสอนหลักสูตรประกาศนียบัตรวิชาชีพและปริญญาตรี"
    },
    {
        "word": "STABLE",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "คอกม้า",
        "hint_en": "A building in which livestock, especially horses, are kept and fed.",
        "hint_th": "โรงเรือนปูด้วยฟางแห้ง สำหรับเป็นที่หลับนอนและให้อาหารสัตว์สี่เท้าแสนสง่างาม"
    },
    {
        "word": "MONUMENT",
        "length": 8,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "อนุสาวรีย์",
        "hint_en": "A statue or structure erected to commemorate a notable person or event.",
        "hint_th": "รูปปั้นหรือสิ่งก่อสร้างทางประวัติศาสตร์ใจกลางวงเวียนเพื่อรำลึกถึงวีรชนผู้กล้า"
    },
    {
        "word": "GARDEN",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สวนดอกไม้",
        "hint_en": "A piece of ground adjoining a house used for growing flowers and plants.",
        "hint_th": "บริเวณแปลงดินที่ปลูกไม้ประดับ กุหลาบ และกล้วยไม้สวยงามสดชื่นรอบตัวบ้าน"
    },
    {
        "word": "PARK",
        "length": 4,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "สวนสาธารณะ",
        "hint_en": "A large public green area in a town used for recreation.",
        "hint_th": "พื้นที่สีเขียวกลางเมือง มีต้นไม้ร่มรื่น สระน้ำ และทางวิ่งออกกำลังกายสำหรับทุกคน"
    },
    {
        "word": "CLINIC",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "คลินิก",
        "hint_en": "An establishment or hospital department where outpatients are given medical advice.",
        "hint_th": "สถานพยาบาลขนาดย่อมตามตึกแถว สำหรับตรวจรักษาไข้หวัดทั่วไปแบบไม่ต้องนอนค้าง"
    },
    {
        "word": "VILLAGE",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "หมู่บ้าน",
        "hint_en": "A group of houses and associated buildings situated in rural area.",
        "hint_th": "ชุมชนบ้านเรือนขนาดเล็กแถบชนบทที่มีผู้ใหญ่บ้านคอยดูแลความเป็นอยู่"
    },
    {
        "word": "SUBURB",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "ชานเมือง",
        "hint_en": "An outlying district of a city, especially a residential one.",
        "hint_th": "ย่านที่พักอาศัยแถบนอกเมืองใหญ่ หลีกหนีความแออัดของศูนย์กลางเศรษฐกิจ"
    },
    {
        "word": "DORMITORY",
        "length": 9,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "หอพักนักศึกษา",
        "hint_en": "A large bedroom for a number of people in a school or institution.",
        "hint_th": "อาคารที่พักอาศัยร่วมกันของนักเรียนหรือนิสิตภายในรั้วมหาวิทยาลัย"
    },
    {
        "word": "CANYON",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "หุบโกรกผา",
        "hint_en": "A deep gorge, typically one with a river flowing through it.",
        "hint_th": "ซอกผาหินลึกชันที่เกิดจากกระแสน้ำกัดเซาะมานานนับล้านปี เช่น แกรนด์แคนยอน"
    },
    {
        "word": "ISLAND",
        "length": 6,
        "category": "Places & Buildings",
        "difficulty": "Basic",
        "translation_th": "เกาะกลางทะเล",
        "hint_en": "A piece of land surrounded entirely by water.",
        "hint_th": "ผืนแผ่นดินที่มีน้ำทะเลล้อมรอบทุกทิศทาง มีหาดทรายขาวและต้นมะพร้าว"
    },
    {
        "word": "MOTEL",
        "length": 5,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "โรงแรมริมทางหลวง",
        "hint_en": "A roadside hotel designed primarily for motorists, having parking near rooms.",
        "hint_th": "ที่พักค้างแรมริมถนนหลวง มีช่องจอดรถอยู่ตรงหน้าประตูห้องพักแต่ละห้อง"
    },
    {
        "word": "GALLERY",
        "length": 7,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "หอศิลป์",
        "hint_en": "A room or building for the display or sale of works of art.",
        "hint_th": "ห้องโถงไฟสลัวสำหรับแขวนภาพวาดและจัดแสดงผลงานประติมากรรมร่วมสมัย"
    },
    {
        "word": "RESIDENCE",
        "length": 9,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "คฤหาสน์ที่พัก",
        "hint_en": "A person's home; the place where someone lives, especially large house.",
        "hint_th": "บ้านพักอาศัยหลังใหญ่โตโอ่อ่า มีรั้วรอบขอบชิดสำหรับครอบครัวตระกูลดัง"
    },
    {
        "word": "FORTRESS",
        "length": 8,
        "category": "Places & Buildings",
        "difficulty": "Intermediate",
        "translation_th": "ป้อมปราการ",
        "hint_en": "A heavily protected stronghold designed for military defense.",
        "hint_th": "แนวค่ายกำแพงหินหนาทึบสำหรับตั้งรับการรุกรานจากข้าศึกในศึกสงคราม"
    },

    # ==================== NATURE & WEATHER (40 words) ====================
    {
        "word": "FOREST",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ป่าไม้",
        "hint_en": "A large area covered chiefly with trees and undergrowth.",
        "hint_th": "อาณาเขตดงพงไพรที่มีต้นไม้ใหญ่เขียวชอุ่มขึ้นหนาทึบ เป็นแหล่งอาศัยของสัตว์ป่า"
    },
    {
        "word": "JUNGLE",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ป่าดงดิบ",
        "hint_en": "An area of land overgrown with dense tropical forest and tangled vegetation.",
        "hint_th": "พงพีเขตร้อนชื้น มีเถาวัลย์ระโยงระยางและพืชพรรณรกชัฏ แสงแดดส่องแทบไม่ถึงพื้น"
    },
    {
        "word": "DESERT",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ทะเลทราย",
        "hint_en": "A barren, dry area of land with little water and sparse vegetation.",
        "hint_th": "เวิ้งผืนทรายกว้างใหญ่สุดลูกหูลูกตา อากาศร้อนจัด มีต้นกระบองเพชรขึ้นประปราย"
    },
    {
        "word": "MOUNTAIN",
        "length": 8,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ภูเขาสูง",
        "hint_en": "A large natural elevation of the earth's surface rising abruptly from level.",
        "hint_th": "ยอดหินธรรมชาติที่ยกตัวสูงเสียดฟ้า มีอากาศหนาวเย็นและปกคลุมด้วยทะเลหมอก"
    },
    {
        "word": "VOLCANO",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ภูเขาไฟ",
        "hint_en": "A mountain or hill having a crater through which lava and gas erupt.",
        "hint_th": "ปล่องธรณีที่มีแมกมาร้อนระอุและพ่นลาวาสีแดงเพลิงออกมาเมื่อเกิดการปะทุ"
    },
    {
        "word": "VALLEY",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "หุบเขา",
        "hint_en": "A low area of land between hills or mountains, typically with a river.",
        "hint_th": "ที่ราบลุ่มแอ่งกระทะที่ขนาบข้างด้วยทิวเขาสูง มีสายน้ำไหลผ่านตรงกลาง"
    },
    {
        "word": "RIVER",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "แม่น้ำ",
        "hint_en": "A large natural stream of water flowing in a channel to the sea.",
        "hint_th": "สายน้ำธรรมชาติขนาดใหญ่ที่ไหลคดเคี้ยวจากยอดเขาสูงลงสู่ปากอ่าวในทะเล"
    },
    {
        "word": "STREAM",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ลำธาร",
        "hint_en": "A small, narrow river of clear fresh water.",
        "hint_th": "สายน้ำใสไหลเอื่อยๆ ไหลผ่านโขดหินในป่า มีเสียงน้ำกระทบหินดังกังวาน"
    },
    {
        "word": "WATERFALL",
        "length": 9,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "น้ำตก",
        "hint_en": "A cascade of water falling from a height, formed when a stream flows over a precipice.",
        "hint_th": "มวลน้ำธรรมชาติที่ไหลทิ้งตัวลงมาจากหน้าผาสูงสู่แอ่งน้ำด้านล่างจนเกิดละอองฟุ้ง"
    },
    {
        "word": "OCEAN",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "มหาสมุทร",
        "hint_en": "A very large expanse of sea, in particular each of the main areas.",
        "hint_th": "ผืนน้ำเค็มเวิ้งว้างอันกว้างใหญ่ไพศาลที่ครอบคลุมพื้นที่ส่วนใหญ่ของดาวโลก"
    },
    {
        "word": "GLACIER",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ธารน้ำแข็ง",
        "hint_en": "A slowly moving mass or river of compacted ice on high ground.",
        "hint_th": "ก้อนหิมะอัดแน่นขนาดยักษ์สีฟ้าครามที่ค่อยๆ ไถลตัวเคลื่อนที่ช้าๆ ในแถบขั้วโลก"
    },
    {
        "word": "BREEZE",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "สายลมเอื่อย",
        "hint_en": "A gentle, refreshing light wind.",
        "hint_th": "กระแสลมพัดเบาๆ เย็นชื่นใจริมชายทะเล ช่วยให้รู้สึกผ่อนคลายสบายตัว"
    },
    {
        "word": "STORM",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "พายุฝน",
        "hint_en": "A violent disturbance of the atmosphere with strong winds and heavy rain.",
        "hint_th": "สภาพอากาศแปรปรวน ลมกรรโชกแรง ฝนตกกระหน่ำ และท้องฟ้ามืดครึ้มมัวมน"
    },
    {
        "word": "THUNDER",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ฟ้าร้อง",
        "hint_en": "A loud rumbling noise heard after a flash of lightning.",
        "hint_th": "เสียงคำรามดังกึกก้องกัมปนาทสะเทือนเลื่อนลั่นบนท้องฟ้าหลังประกายแสงสว่างวาบ"
    },
    {
        "word": "LIGHTNING",
        "length": 9,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ฟ้าผ่า",
        "hint_en": "The occurrence of a natural electrical discharge of very short duration between clouds.",
        "hint_th": "เส้นประกายแสงไฟฟ้าสีเงินฟาดเปรี้ยงลงมาจากเมฆดำสู่ยอดต้นไม้หรือตึกสูง"
    },
    {
        "word": "TORNADO",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "พายุงวงช้าง",
        "hint_en": "A destructive vortex of violently rotating winds having the appearance of a funnel.",
        "hint_th": "เกลียวลมหมุนทรงกรวยคว่ำที่ดูดเอาหลังคาบ้านและสิ่งของลอยขึ้นสู่อากาศ"
    },
    {
        "word": "HURRICANE",
        "length": 9,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "พายุไซโคลน",
        "hint_en": "A storm with a violent wind, in particular a tropical cyclone in the Caribbean.",
        "hint_th": "มหาวาตภัยหมุนวนขนาดมหึมาในมหาสมุทร มีตาพายุอยู่ตรงกลางและคลื่นซัดฝั่งรุนแรง"
    },
    {
        "word": "RAINBOW",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "รุ้งกินน้ำ",
        "hint_en": "An arch of colors formed in the sky in caused by the refraction of sunlight.",
        "hint_th": "แถบโค้งเจ็ดสีพาดผ่านท้องฟ้าหลังละอองฝนสลายตัวเมื่อโดนแสงแดดส่องกระทบ"
    },
    {
        "word": "SUNSHINE",
        "length": 8,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "แสงแดด",
        "hint_en": "Direct sunlight unbroken by cloud, giving warmth and light.",
        "hint_th": "ไออุ่นและลำแสงสีทองเจิดจ้าที่ส่องลงมาจากดวงอาทิตย์ในยามกลางวัน"
    },
    {
        "word": "DROUGHT",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ความแห้งแล้ง",
        "hint_en": "A prolonged period of abnormally low rainfall leading to a shortage of water.",
        "hint_th": "ผืนดินแตกระแหง ฝนทิ้งช่วงเป็นเวลานานจนลำน้ำและเขื่อนเหือดแห้งขอด"
    },
    {
        "word": "BLIZZARD",
        "length": 8,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "พายุหิมะ",
        "hint_en": "A severe snowstorm with high winds and low visibility.",
        "hint_th": "เกล็ดน้ำแข็งสีขาวพัดกระหน่ำด้วยลมแรงจัดจนมองไม่เห็นทางข้างหน้าและหนาวจับใจ"
    },
    {
        "word": "FOGGY",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "หมอกลงจัด",
        "hint_en": "Full of thick fog obscuring visibility.",
        "hint_th": "ละอองน้ำลอยคลุมพื้นผิวถนนในตอนเช้าตรู่ ขาวโพลนจนต้องเปิดไฟหน้ารถระวังภัย"
    },
    {
        "word": "CLOUDY",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "มีเมฆมาก",
        "hint_en": "Covered with or characterized by clouds in the sky.",
        "hint_th": "ท้องฟ้าถูกปกคลุมไปด้วยก้อนปุยสีขาวหรือสีเทาเต็มผืนฟ้า บดบังแสงดวงตะวัน"
    },
    {
        "word": "SUNSET",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "พระอาทิตย์ตกดิน",
        "hint_en": "The time in the evening when the sun disappears below the western horizon.",
        "hint_th": "ช่วงเวลาพลบค่ำที่ดวงตะวันสีส้มกลมโตค่อยๆ ลับขอบฟ้าไปทางทิศตะวันตก"
    },
    {
        "word": "SUNRISE",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "พระอาทิตย์ขึ้น",
        "hint_en": "The time in the morning when the sun appears above the eastern horizon.",
        "hint_th": "แสงแรกแห่งรุ่งอรุณที่โผล่พ้นทิวเขาทางทิศตะวันออกเพื่อเริ่มต้นวันใหม่"
    },
    {
        "word": "HORIZON",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "เส้นขอบฟ้า",
        "hint_en": "The line at which the earth's surface and the sky appear to meet.",
        "hint_th": "แนวเส้นนำสายตาตรงจุดบรรจบระหว่างแผ่นน้ำทะเลกับผืนฟ้ายามมองไปไกลๆ"
    },
    {
        "word": "TSUNAMI",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "สึนามิ",
        "hint_en": "A long high sea wave caused by an earthquake underwater.",
        "hint_th": "คลื่นยักษ์ใต้ทะเลสูงเสียดฟ้า ซัดถล่มชายฝั่งอย่างรุนแรงหลังเกิดแผ่นดินไหวใต้สมุทร"
    },
    {
        "word": "MEADOW",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ทุ่งหญ้า",
        "hint_en": "A piece of grassland, especially one used for hay or pasture.",
        "hint_th": "ลานหญ้าเขียวขจีแซมด้วยดอกไม้ป่า มีฝูงวัวแกะเล็มหญ้าอย่างสงบสุข"
    },
    {
        "word": "SWAMP",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "หนองบึง",
        "hint_en": "An area of low-lying, uncultivated ground where water collects.",
        "hint_th": "พื้นที่ชุ่มน้ำดินโคลนแฉะ มีต้นกกขึ้นรกชัฏและเป็นแหล่งอาศัยของจระเข้"
    },
    {
        "word": "CLIFF",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "หน้าผาสูงชัน",
        "hint_en": "A steep rock face, especially at the edge of the sea.",
        "hint_th": "แนวหินตั้งตรงดิ่งตัดฉากริมทะเล มองลงไปข้างล่างแล้วชวนให้รู้สึกหวาดเสียว"
    },
    {
        "word": "REEF",
        "length": 4,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "แนวปะการัง",
        "hint_en": "A ridge of jagged rock, coral, or sand just above or below the water surface.",
        "hint_th": "ดงสิ่งมีชีวิตใต้ทะเลหลากสีสันสดใส เป็นที่หลบภัยของฝูงปลาการ์ตูนตัวจิ๋ว"
    },
    {
        "word": "SHORE",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ชายฝั่ง",
        "hint_en": "The land along the edge of a sea, lake, or other large body of water.",
        "hint_th": "แนวขอบดินหรือทรายที่เกลียวคลื่นขาวซัดสาดเข้ามาสัมผัสตลอดเวลา"
    },
    {
        "word": "COAST",
        "length": 5,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ชายทะเล",
        "hint_en": "The part of the land near the sea; the edge of the land.",
        "hint_th": "บริเวณรอยต่อระหว่างแผ่นดินกับมหาสมุทร มีลมพัดและกลิ่นไอเกลือทะเล"
    },
    {
        "word": "GALAXY",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ดาราจักร",
        "hint_en": "A system of millions or billions of stars, together with gas and dust.",
        "hint_th": "กลุ่มดาวฤกษ์นับแสนล้านดวงหมุนวนเป็นเกลียวในห้วงอวกาศ เช่น ทางช้างเผือก"
    },
    {
        "word": "METEOR",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ดาวตก",
        "hint_en": "A small body of matter from outer space that enters the earth's atmosphere.",
        "hint_th": "สะเก็ดหินอวกาศที่เสียดสีกับชั้นบรรยากาศจนลุกไหม้เป็นเส้นแสงวาบบนท้องฟ้ายามค่ำคืน"
    },
    {
        "word": "PLANET",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Basic",
        "translation_th": "ดาวเคราะห์",
        "hint_en": "A celestial body moving in an elliptical orbit around a star.",
        "hint_th": "วัตถุท้องฟ้าทรงกลมขนาดใหญ่ที่โคจรรอบดวงอาทิตย์ เช่น ดาวอังคารและดาวพฤหัสบดี"
    },
    {
        "word": "LAGOON",
        "length": 6,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ลากูน",
        "hint_en": "A stretch of salt water separated from the sea by a low sandbank or coral reef.",
        "hint_th": "เวิ้งทะเลสาบน้ำเค็มสีเขียวมรกตนิ่งสงบ ถูกโอบล้อมด้วยแนวสันทรายหรือแนวหินปะการัง"
    },
    {
        "word": "VOLCANIC",
        "length": 8,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "เถ้าภูเขาไฟ",
        "hint_en": "Relating to or produced by a volcano or its eruption.",
        "hint_th": "หินและตะกอนสีดำสนิทที่เกิดจากการเย็นตัวลงของลาวาใต้พิภพ"
    },
    {
        "word": "ICEBERG",
        "length": 7,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "ภูเขาน้ำแข็ง",
        "hint_en": "A large floating mass of ice detached from a glacier carried out to sea.",
        "hint_th": "ก้อนน้ำแข็งมหึมาลอยกลางทะเล ส่วนใหญ่มักจมอยู่ใต้น้ำ เคยชนเรือไททานิคอับปาง"
    },
    {
        "word": "EARTHQUAKE",
        "length": 10,
        "category": "Nature & Weather",
        "difficulty": "Intermediate",
        "translation_th": "แผ่นดินไหว",
        "hint_en": "A sudden and violent shaking of the ground, sometimes causing great destruction.",
        "hint_th": "ภัยธรรมชาติใต้พิภพที่แผ่นเปลือกโลกเคลื่อนตัวชนกันจนอาคารบ้านเรือนสั่นสะเทือนโยกคลอน"
    }
]
